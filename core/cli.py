#!/usr/bin/env python3
"""
core/cli.py — Interface de Linha de Comando Determinística (~/.local/bin/tyler-core)
====================================================================================
Expondo os subcomandos oficiais do T.Y.L.E.R MARK II (Kernel v5.1):
  1. tyler-core boot [--quiet]
  2. tyler-core ingest --cat <cat> --summary "<texto>" [--set key=val ...] [--wake "[[Nota1]],[[Nota2]]"]
  3. tyler-core note <create|update|progress|validate> ...
  4. tyler-core status
  5. tyler-core shutdown
  6. tyler-core weather-sync
  7. tyler-core doctor [--log-evolution "<summary>"] [--component "<comp>"] [--type "<type>"]
"""

from __future__ import annotations

import argparse
import os
import json
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Garante import relativo e absoluto independente de como o script for invocado
SKILL_DIR = Path(os.environ.get("TYLER_SKILL_DIR", str(Path.home() / ".agents" / "skills" / "tyler")))
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

from core.config import (  # noqa: E402
    AUTO_SENSOR_FIELDS,
    CLASSES_DIR,
    NARRATIVE_INFERABLE_FIELDS,
    SCRIPTS_DIR,
    SKILL_ROOT,
    STRICT_HUMAN_FIELDS,
    VALID_EVENT_CATEGORIES,
    get_daily_path,
)
from core.db import (  # noqa: E402
    get_boot_handovers,
    get_day_events,
    get_kinetic_events_for_date,
    get_pending_handovers,
    get_recent_evolutions,
    get_weather_log,
    init_db,
    record_day_event,
    record_evolution_log,
    record_handover,
    resolve_handover,
)
from core.integrations import (  # noqa: E402
    append_the_day_chronicle,
    apply_daily_set_args,
    audit_daily_empty_fields,
    audit_yesterday_daily,
    build_sprint_ascii_charts,
    check_anki_status,
    check_goals_hierarchy_status,
    ensure_daily_note,
    fetch_external_boot_context,
    get_active_cycle_info,
    get_active_goals_and_projects,
    get_hot_palace_last_updated,
    get_sprint_dashboard,
    get_the_day_text_and_word_count,
    get_today_git_commits,
    group_shutdown_missing_fields,
    sync_weather,
)
from core.kinetic_bridge import (  # noqa: E402
    build_vault_note_index,
    clean_wikilink,
    find_note_path,
    run_kinetic_engine_tick,
    wake_note_and_ancestors,
)
from core.schema_loader import get_schema_registry  # noqa: E402
from core.vault_crud import (  # noqa: E402
    create_note,
    update_note,
    update_progress,
    validate_note_file,
)


def cmd_boot(args: argparse.Namespace) -> int:
    """Executa o boot completo da sessão/manhã e imprime o Pacote Único de Contexto."""
    t0 = time.perf_counter()
    init_db()
    daily_res = ensure_daily_note()
    weather_res = sync_weather(inject_daily=True)
    kinetic_res = run_kinetic_engine_tick(dry_run=False)

    if getattr(args, "quiet", False):
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        print(
            f"[tyler-core boot --quiet] Daily={daily_res['path']} | "
            f"Weather={weather_res.get('telemetry', {}).get('env_weather')} | "
            f"Kinetic={kinetic_res.get('status')} ({elapsed_ms}ms)"
        )
        return 0

    cycle_info = get_active_cycle_info()
    events_today = get_day_events()
    anki_info = check_anki_status()
    ext_ctx = fetch_external_boot_context()
    goals_hierarchy = check_goals_hierarchy_status()
    handover_info = get_boot_handovers(stale_hours=48)
    yesterday_audit = audit_yesterday_daily()
    sprint_dashboard = get_sprint_dashboard()
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    compact_cycle = {k: v for k, v in cycle_info.items() if k not in ("path", "macros") or v}
    compact_cycle.pop("path", None)

    payload: Dict[str, Any] = {
        "command": "tyler-core boot",
        "elapsed_ms": elapsed_ms,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "PENDING_HANDOVERS": handover_info["active"],
        "stale_handovers": handover_info["stale_handovers"],
        "YESTERDAY_AUDIT": yesterday_audit,
        "sprint_dashboard": sprint_dashboard,
        "daily_note": {"created": daily_res["created"], "name": Path(daily_res["path"]).stem},
        "weather": weather_res.get("telemetry", {}),
        "active_cycle": compact_cycle,
        "goals_hierarchy": goals_hierarchy,
        "kinetic_status": kinetic_res.get("status"),
        "anki_status": {
            "cards_reviewed_today": anki_info["cards_reviewed_today"],
            "cards_reviewed_yesterday": anki_info.get("cards_reviewed_yesterday", 0),
            "pending_due_queue_now": anki_info.get("pending_due_queue_now", anki_info.get("due_cards_total", 0)),
            "streak_alert": anki_info["streak_alert"],
        },
        "day_events_today": [f"[{e['time']}] [{e['category'].upper()}] {e['summary']}" for e in events_today],
        "git_commits_today": ext_ctx["git_commits_today"],
        "git_commits_sprint": ext_ctx.get("git_commits_sprint", []),
        "calendar_today": ext_ctx["calendar_today"],
        "tasks_pending": ext_ctx["tasks_pending"],
        "telemetry_insights": ext_ctx["telemetry_insights"],
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_weather_sync(args: argparse.Namespace) -> int:
    """Sincroniza apenas o clima de Local na Daily de hoje e no SQLite."""
    init_db()
    ensure_daily_note()
    force_val = getattr(args, "force", False)
    res = sync_weather(inject_daily=True, force=force_val)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("status") == "ok" else 1


def cmd_status(args: argparse.Namespace) -> int:
    """Comando ultrarrápido (<30ms) para hidratação de meio de dia a partir do SQLite local."""
    t0 = time.perf_counter()
    init_db()
    today_iso = datetime.now().strftime("%Y-%m-%d")
    daily_path = get_daily_path()
    events_today = get_day_events(today_iso)
    weather_today = get_weather_log(today_iso)
    kinetic_today = get_kinetic_events_for_date(today_iso)
    cycle_info = get_active_cycle_info()
    goals_ctx = get_active_goals_and_projects()
    audit_info = audit_daily_empty_fields() if daily_path.exists() else {}
    the_day_text, the_day_words = get_the_day_text_and_word_count(daily_path) if daily_path.exists() else ("", 0)
    the_day_alert = None
    if len(events_today) >= 2 and the_day_words < 80:
        the_day_alert = "THE_DAY_TOO_SHALLOW"
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    payload = {
        "command": "tyler-core status",
        "elapsed_ms": elapsed_ms,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "daily_path": str(daily_path),
        "daily_exists": daily_path.exists(),
        "active_cycle": cycle_info,
        "sprint_targets": goals_ctx["targets"],
        "linked_projects": goals_ctx["linked_projects"],
        "weather_cached": weather_today,
        "day_events_count": len(events_today),
        "day_events": events_today,
        "the_day_word_count": the_day_words,
        "the_day_alert": the_day_alert,
        "kinetic_touched_today": kinetic_today,
        "daily_filled_fields": audit_info.get("filled_sample", {}),
        "daily_missing_count": audit_info.get("total_missing", 0),
    }
    if the_day_alert:
        payload["alert"] = the_day_alert
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def _resolve_target_dt(date_arg: Optional[str] = None) -> datetime:
    """Resolve a data lógica da Daily (suporta --date e rollover pós-meia-noite 00h-04h59 antes do boot do novo dia)."""
    if date_arg:
        for fmt in ("%Y-%m-%d", "%d-%m-%Y"):
            try:
                return datetime.strptime(date_arg.strip(), fmt)
            except ValueError:
                continue
    now = datetime.now()
    if 0 <= now.hour < 5:
        prev = now - timedelta(days=1)
        if not get_daily_path(now).exists() and get_daily_path(prev).exists():
            return prev
    return now


def cmd_ingest(args: argparse.Namespace) -> int:
    """
    Registra um fato conversacional no SQLite (day_events), espelha no today_stream.md,
    aplica mutações --set na Daily alvo e executa Auto-Wake (--wake) nas notas citadas.
    """
    init_db()
    target_dt = _resolve_target_dt(getattr(args, "date", None))
    set_pairs: List[str] = args.set or []
    daily_update_res: Dict[str, Any] = {}
    if set_pairs:
        daily_update_res = apply_daily_set_args(set_pairs, dt=target_dt)

    woken_all: List[str] = []
    if args.wake:
        idx = build_vault_note_index()
        raw_items: List[str] = []
        for w_arg in args.wake:
            raw_items.extend([x.strip() for x in w_arg.split(",") if x.strip()])
        for item in raw_items:
            npath = find_note_path(item, idx)
            if npath:
                w = wake_note_and_ancestors(npath, increment_parent_current=False, index=idx)
                for entity in w:
                    if entity not in woken_all:
                        woken_all.append(entity)
            else:
                woken_all.append(f"NOT_FOUND:{clean_wikilink(item)}")

    metrics_delta = daily_update_res.get("updated_fields", {})
    ev_id = record_day_event(
        category=args.cat,
        summary=args.summary,
        metrics_delta=metrics_delta,
        entities_woken=woken_all,
        dt=target_dt,
        mirror_stream=True,
    )

    # 1. Trata Handover Matinal (--handover / --resolve-handover)
    handover_id = None
    if getattr(args, "handover", None):
        handover_id = record_handover(args.handover)

    resolved_handovers = 0
    if getattr(args, "resolve_handover", None):
        resolved_handovers = resolve_handover(args.resolve_handover)

    # 2. Injeta texto em **The Day (AI):** se fornecido (--the-day ou --the-day-file)
    the_day_injected = False
    the_day_text = getattr(args, "the_day", None)
    the_day_file = getattr(args, "the_day_file", None)
    if the_day_file:
        td_path = Path(the_day_file)
        if td_path.exists():
            the_day_text = td_path.read_text(encoding="utf-8")
        else:
            print(json.dumps({"status": "error", "message": f"Arquivo --the-day-file não encontrado: {the_day_file}"}, ensure_ascii=False))
            return 1

    if the_day_text:
        ensure_daily_note(target_dt)
        dpath = get_daily_path(target_dt)
        overwrite_mode = bool(getattr(args, "the_day_overwrite", False))
        the_day_injected = append_the_day_chronicle(dpath, the_day_text, overwrite=overwrite_mode)

    out = {
        "status": "ingested",
        "target_date": target_dt.strftime("%Y-%m-%d"),
        "event_id": ev_id,
        "category": args.cat,
        "summary": args.summary,
        "daily_fields_updated": metrics_delta,
        "entities_woken": woken_all,
        "handover_id": handover_id,
        "resolved_handovers": resolved_handovers,
        "the_day_injected": the_day_injected,
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


def cmd_note(args: argparse.Namespace) -> int:
    """Subcomandos do Gatekeeper 3NF: create | update | progress | validate."""
    init_db()
    sub = args.note_action
    pow_mode = not getattr(args, "preserve_time", False)

    if sub == "create":
        props: Dict[str, Any] = {}
        if args.props:
            try:
                props = json.loads(args.props)
            except Exception as exc:
                print(json.dumps({"status": "error", "message": f"JSON inválido em --props: {exc}"}, ensure_ascii=False))
                return 1

        body_str = args.body or ""
        if args.body_file:
            bf = Path(args.body_file)
            if bf.exists():
                body_str = bf.read_text(encoding="utf-8")

        res = create_note(
            class_name=args.note_class,
            title=args.title,
            parent=args.parent,
            props=props,
            body_text=body_str,
            pow_mode=pow_mode,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "created" else 1

    if sub == "update":
        props = {}
        if args.props:
            try:
                props = json.loads(args.props)
            except Exception as exc:
                print(json.dumps({"status": "error", "message": f"JSON inválido em --props: {exc}"}, ensure_ascii=False))
                return 1

        append_str = args.append_body
        if getattr(args, "append_body_file", None):
            abf = Path(args.append_body_file)
            if abf.exists():
                append_str = abf.read_text(encoding="utf-8")

        res = update_note(
            note_ref=args.target,
            props=props,
            append_body=append_str,
            pow_mode=pow_mode,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "updated" else 1

    if sub == "progress":
        res = update_progress(
            note_ref=args.target,
            add_delta=args.add,
            set_value=args.set_val,
            pow_mode=pow_mode,
            log_entry=getattr(args, "log_entry", None),
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") in ("in_progress", "done") else 1

    if sub == "validate":
        res = validate_note_file(
            note_ref=args.target,
            fix_formatting=args.fix,
            preserve_time=not getattr(args, "pow", False),
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("valid") else 1

    return 1


def cmd_shutdown(args: argparse.Namespace) -> int:
    """
    Máquina de estados do Fechamento Noturno (Shutdown v5.3 — Payload Enxuto < 5 KB):
    1. Sincroniza clima final e agrupa STRICT_HUMAN_FIELDS em 4 blocos humanos + protocolo de remédios do dia.
    2. Injeta anki_hard_stop, the_day_word_count, hot_palace_last_updated e telemetry_insights (--insights-json).
    3. Aos domingos, inclui resumo compacto de telemetry-auditor (--days 7).
    """
    t0 = time.perf_counter()
    init_db()
    target_dt = _resolve_target_dt(getattr(args, "date", None))
    target_iso = target_dt.strftime("%Y-%m-%d")
    ensure_daily_note(target_dt)
    weather_res = sync_weather(dt=target_dt, inject_daily=True)
    audit_res = audit_daily_empty_fields(dt=target_dt)
    anki_res = check_anki_status()
    timeline = get_day_events(target_iso)
    kinetic_touched = get_kinetic_events_for_date(target_iso)
    goals_ctx = get_active_goals_and_projects(target_dt)
    sprint_dash = get_sprint_dashboard(target_dt)
    commits_today = get_today_git_commits(target_dt)

    telemetry_insights: Any = None
    try:
        ti_proc = subprocess.run(
            [sys.executable, str(Path(os.environ.get("TYLER_SCRIPTS_DIR", str(Path.home() / ".agents" / "scripts"))) / "daily_telemetry.py"), "--insights-json"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if ti_proc.returncode == 0 and ti_proc.stdout.strip():
            telemetry_insights = json.loads(ti_proc.stdout)
    except Exception:
        pass

    weekly_7d: Optional[Dict[str, Any]] = None
    is_sunday = target_dt.weekday() == 6
    if is_sunday:
        try:
            ta_proc = subprocess.run(
                [sys.executable, str(Path(os.environ.get("TYLER_SCRIPTS_DIR", str(Path.home() / ".agents" / "scripts"))) / "telemetry_auditor.py"), "--days", "7", "--format", "json"],
                capture_output=True,
                text=True,
                timeout=12,
            )
            if ta_proc.returncode == 0:
                raw_w = json.loads(ta_proc.stdout)
                if isinstance(raw_w, dict):
                    weekly_7d = {k: v for k, v in raw_w.items() if k in ("period", "days_count", "summary", "averages", "highlights")}
        except Exception:
            pass

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    all_empty: List[str] = []
    for g, f_list in audit_res.get("missing_by_group", {}).items():
        all_empty.extend(f_list)

    strict_human_missing = [f for f in all_empty if f in STRICT_HUMAN_FIELDS]
    narrative_inferable_missing = [f for f in all_empty if f in NARRATIVE_INFERABLE_FIELDS]
    auto_sensor_missing = [f for f in all_empty if f in AUTO_SENSOR_FIELDS]
    grouped_human = group_shutdown_missing_fields(strict_human_missing)

    shutdown_daily_path = Path(audit_res.get("daily_path", get_daily_path()))
    _, the_day_words = get_the_day_text_and_word_count(shutdown_daily_path) if shutdown_daily_path.exists() else ("", 0)
    the_day_alert = "THE_DAY_TOO_SHALLOW" if (len(timeline) >= 2 and the_day_words < 80) else None

    reviewed_today = int(anki_res.get("cards_reviewed_today", 0))
    anki_hard_stop = reviewed_today == 0

    filled_compact = {
        k: v
        for k, v in (audit_res.get("filled_sample") or {}).items()
        if v not in (None, "", [], "[]")
    }

    compact_timeline = [
        f"[{e['time'][:5]}] [{e['category'].upper()}] {(e['summary'][:100] + '...') if len(e['summary']) > 100 else e['summary']}"
        for e in timeline[-8:]
    ]
    compact_kinetic = [f"{k['action']}: {k['note_name']}" for k in kinetic_touched]
    sprint_targets_compact = [
        {
            "title": t["title"],
            "cur": t["current"],
            "tgt": t["target"],
            "pct": t["progress_pct"],
        }
        for t in (goals_ctx.get("targets") or [])
        if t.get("horizon") == "sprint"
    ]

    payload: Dict[str, Any] = {
        "command": "tyler-core shutdown",
        "elapsed_ms": elapsed_ms,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "is_sunday": is_sunday,
        "daily_name": shutdown_daily_path.stem,
        "the_day_word_count": the_day_words,
        "the_day_alert": the_day_alert,
        "hot_palace_last_updated": get_hot_palace_last_updated(),
        "anki_hard_stop": anki_hard_stop,
        "anki_status": {
            "cards_reviewed_today": reviewed_today,
            "cards_reviewed_yesterday": anki_res.get("cards_reviewed_yesterday", 0),
            "pending_due_queue_now": anki_res.get("pending_due_queue_now", anki_res.get("due_cards_total", 0)),
            "reviewed_decks_today": anki_res.get("reviewed_decks_today", {}),
            "streak_alert": bool(anki_res.get("streak_alert", True)),
        },
        "weather_final": weather_res.get("telemetry", {}),
        "strict_human_missing_grouped": grouped_human,
        "strict_human_missing_count": len(strict_human_missing),
        "narrative_inferable_missing": narrative_inferable_missing,
        "auto_sensor_missing": auto_sensor_missing,
        "filled_fields": filled_compact,
        "timeline_today": compact_timeline,
        "kinetic_touched": compact_kinetic,
        "git_commits_today": commits_today,
        "sprint_targets": sprint_targets_compact,
        "ascii_charts": build_sprint_ascii_charts(sprint_dash, dt=target_dt),
        "telemetry_insights": telemetry_insights,
    }
    if the_day_alert:
        payload["alert"] = the_day_alert
    if weekly_7d:
        payload["weekly_7d_summary"] = weekly_7d

    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_debrief(args: argparse.Namespace) -> int:
    """
    Etapa 2 do Fechamento (Shutdown v5.3.1):
    Dispara após gravar o YAML de hoje (ou com --dry-run-json em memória sem tocar disco),
    rodando daily_telemetry --project-48h + --insights-json e gerando os gráficos ASCII atualizados.
    """
    t0 = time.perf_counter()
    init_db()

    sim_json_str = getattr(args, "dry_run_json", None)
    today_overrides: Optional[Dict[str, Any]] = None
    target_overrides: Optional[Dict[str, Dict[str, Any]]] = None
    extra_commits: List[str] = []

    if sim_json_str:
        try:
            raw_sim = json.loads(sim_json_str)
            if isinstance(raw_sim, dict):
                target_overrides = raw_sim.pop("_target_overrides", None)
                extra_commits = raw_sim.pop("_commits_today", []) or []
                today_overrides = raw_sim
        except Exception as exc:
            print(json.dumps({"status": "error", "message": f"dry-run-json inválido: {exc}"}, ensure_ascii=False))
            return 1

    target_dt = _resolve_target_dt(getattr(args, "date", None))
    target_iso = target_dt.strftime("%Y-%m-%d")
    sprint_dash = get_sprint_dashboard(target_dt)
    commits_today = extra_commits or get_today_git_commits(target_dt)
    timeline = get_day_events(target_iso)
    daily_path = get_daily_path(target_dt)

    # Executa --project-48h --json e --insights-json em paralelo (com --simulate-json se dry-run)
    proj_cmd = [sys.executable, str(Path(os.environ.get("TYLER_SCRIPTS_DIR", str(Path.home() / ".agents" / "scripts"))) / "daily_telemetry.py"), "--project-48h", "--json"]
    ins_cmd = [sys.executable, str(Path(os.environ.get("TYLER_SCRIPTS_DIR", str(Path.home() / ".agents" / "scripts"))) / "daily_telemetry.py"), "--insights-json"]
    if today_overrides is not None:
        sim_arg = json.dumps(today_overrides, ensure_ascii=False)
        proj_cmd.extend(["--simulate-json", sim_arg])
        ins_cmd.extend(["--simulate-json", sim_arg])

    proj_48h: Any = None
    tel_insights: Any = None
    try:
        p1 = subprocess.run(proj_cmd, capture_output=True, text=True, timeout=10)
        if p1.returncode == 0 and p1.stdout.strip():
            proj_48h = json.loads(p1.stdout)
    except Exception:
        pass
    try:
        p2 = subprocess.run(ins_cmd, capture_output=True, text=True, timeout=10)
        if p2.returncode == 0 and p2.stdout.strip():
            tel_insights = json.loads(p2.stdout)
    except Exception:
        pass

    charts = build_sprint_ascii_charts(
        sprint_dash,
        today_overrides=today_overrides,
        target_overrides=target_overrides,
        dt=target_dt,
    )
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    payload = {
        "command": "tyler-core debrief",
        "dry_run": today_overrides is not None,
        "elapsed_ms": elapsed_ms,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "daily_name": daily_path.stem,
        "hot_palace_last_updated": get_hot_palace_last_updated(),
        "git_commits_today": commits_today,
        "ascii_charts": charts,
        "projection_48h": proj_48h,
        "telemetry_insights": tel_insights,
        "timeline_today": [
            f"[{e['time'][:5]}] [{e['category'].upper()}] {(e['summary'][:100] + '...') if len(e['summary']) > 100 else e['summary']}"
            for e in timeline[-8:]
        ],
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    """
    Motor de Auto-Diagnóstico e Governança Evolutiva (SOP 00):
    1. Compila todos os módulos Python em skills/tyler/core/ e ~/.agents/scripts/ via py_compile.
    2. Audita os tetos de tamanho (Token Budgets) de SKILL.md, memory_hot_palace.md, today_stream.md, sops/ e subagents/.
    3. Verifica paridade dinâmica entre as 20 classes de Central/Configs/Classes/ e seus Templates.
    4. Registra evolução na tabela evolution_log (se --log-evolution for informado e status == healthy).
    """
    import py_compile

    t0 = time.perf_counter()
    init_db()
    issues: List[str] = []

    # 1. Auditoria de Sintaxe Python (core/*.py + ~/.agents/scripts/*.py)
    agents_scripts_dir = Path(os.environ.get("TYLER_SCRIPTS_DIR", str(Path.home() / ".agents" / "scripts")))
    py_files = sorted(
        list((SKILL_ROOT / "core").glob("*.py"))
        + list(agents_scripts_dir.glob("*.py"))
        + list((agents_scripts_dir / "google").glob("*.py"))
        + list(SCRIPTS_DIR.glob("*.py"))
    )
    py_compiled = 0
    for pf in py_files:
        try:
            py_compile.compile(str(pf), doraise=True)
            py_compiled += 1
        except Exception as exc:
            issues.append(f"Python syntax error em {pf.name}: {exc}")

    # 2. Auditoria de Orçamento de Contexto (Markdown Size Budgets)
    budgets: List[Tuple[Path, float]] = [
        (SKILL_ROOT / "SKILL.md", 10.0),
        (SKILL_ROOT / "state" / "memory_hot_palace.md", 6.0),
        (SKILL_ROOT / "state" / "today_stream.md", 12.0),
    ]
    for sop_f in sorted((SKILL_ROOT / "sops").glob("*.md")):
        budgets.append((sop_f, 14.0))
    for sub_f in sorted((SKILL_ROOT / "subagents").glob("*.md")):
        budgets.append((sub_f, 10.0))

    md_audit: Dict[str, Dict[str, Any]] = {}
    for md_path, max_kb in budgets:
        rel = str(md_path.relative_to(SKILL_ROOT))
        if not md_path.exists():
            issues.append(f"Arquivo obrigatório ausente: {rel}")
            continue
        size_kb = round(md_path.stat().st_size / 1024.0, 2)
        lines_cnt = len(md_path.read_text(encoding="utf-8").splitlines())
        ok = size_kb <= max_kb
        md_audit[rel] = {
            "lines": lines_cnt,
            "size_kb": size_kb,
            "budget_kb": max_kb,
            "ok": ok,
        }
        if not ok:
            issues.append(f"Estouro de orçamento em {rel}: {size_kb} KB > limite de {max_kb} KB")

    # 3. Paridade de Schema e Templates do Vault v5.0 (20 classes: 3 abstratas/base + 17 concretas com template)
    abstract_or_singleton_classes = {"classBase", "classTracked", "classHub"}
    reg = get_schema_registry()
    class_files = sorted(CLASSES_DIR.glob("class*.md"))
    classes_loaded = 0
    templates_verified = 0
    for cf in class_files:
        cname = cf.stem
        spec = reg.get_class(cname)
        if not spec:
            issues.append(f"Falha ao carregar classe no SchemaRegistry: {cname}")
            continue
        classes_loaded += 1
        if cname in abstract_or_singleton_classes:
            continue
        tpl_text = reg.load_template_text(cname)
        if not tpl_text:
            issues.append(f"Template ausente para a classe: {cname}")
        else:
            templates_verified += 1

    healthy = len(issues) == 0
    logged_evolution_id = None
    if healthy and getattr(args, "log_evolution", None):
        comp = getattr(args, "component", None) or "kernel"
        ctype = getattr(args, "change_type", None) or "evolution"
        logged_evolution_id = record_evolution_log(
            summary=args.log_evolution,
            component=comp,
            change_type=ctype,
        )
        record_day_event(
            category="system",
            summary=f"[EVOLUTION/{comp.upper()}] {args.log_evolution}",
            mirror_stream=True,
        )

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    payload = {
        "command": "tyler-core doctor",
        "status": "healthy" if healthy else "degraded",
        "healthy": healthy,
        "elapsed_ms": elapsed_ms,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "python_compilation": {
            "files_checked": len(py_files),
            "files_compiled_ok": py_compiled,
        },
        "schema_parity": {
            "class_files_found": len(class_files),
            "classes_loaded_ok": classes_loaded,
            "templates_verified_ok": templates_verified,
        },
        "markdown_budgets": md_audit,
        "issues": issues,
        "evolution_logged_id": logged_evolution_id,
        "recent_evolutions": get_recent_evolutions(limit=5),
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0 if healthy else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tyler-core",
        description="T.Y.L.E.R MARK II (Kernel v5.1) — Espinha Dorsal Determinística",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # 1. boot
    p_boot = sub.add_parser("boot", help="Inicializa a Daily de hoje, sincroniza clima, roda tick cinético e retorna contexto")
    p_boot.add_argument("--quiet", action="store_true", help="Execução silenciosa para systemd timer")

    # 2. ingest
    p_ing = sub.add_parser("ingest", help="Registra fato conversacional no SQLite, today_stream e YAML da Daily")
    p_ing.add_argument("--cat", required=True, choices=VALID_EVENT_CATEGORIES, help="Categoria do evento")
    p_ing.add_argument("--summary", required=True, help="Resumo factual do evento relatado pelo usuário")
    p_ing.add_argument("--set", nargs="*", help="Pares key=val ou key=+N para atualizar o YAML da Daily de hoje")
    p_ing.add_argument("--wake", action="append", help="Nota(s) para Auto-Wake (ex: '[[Project-Core]],[[Venture-Alpha]]')")
    p_ing.add_argument("--handover", type=str, help="Grava pendência na tabela morning_handover para ser cobrada no próximo boot")
    p_ing.add_argument("--resolve-handover", type=str, help="Marca pendência de handover como resolvida por ID ou 'all'")
    p_ing.add_argument("--the-day", type=str, help="Injeta parágrafo narrativo analítico sob **The Day (AI):** na Daily")
    p_ing.add_argument("--the-day-file", type=str, help="Caminho de arquivo contendo texto analítico para **The Day (AI):**")
    p_ing.add_argument("--the-day-overwrite", action="store_true", help="Sobrescreve a seção **The Day (AI):** em vez de acumular parágrafo")
    p_ing.add_argument("--date", type=str, default=None, help="Data alvo opcional (YYYY-MM-DD) para ingestão retroativa")

    # 3. note
    p_note = sub.add_parser("note", help="Gatekeeper 3NF de criação, edição, progresso e validação de notas")
    note_sub = p_note.add_subparsers(dest="note_action", required=True)

    # note create
    nc = note_sub.add_parser("create", help="Cria nova nota validando schema, 3NF e anti-setext")
    nc.add_argument("--class", dest="note_class", required=True, help="Nome da classe (ex: classZettel, classLiterature, classDoc)")
    nc.add_argument("--title", required=True, help="Título da nota")
    nc.add_argument("--parent", required=True, help="Parent 3NF (ex: '[[Software Engineering]]')")
    nc.add_argument("--props", type=str, help="JSON de propriedades extras (ex: '{\"Subtype\":\"atomic\"}')")
    nc.add_argument("--body", type=str, help="Texto do corpo da nota")
    nc.add_argument("--body-file", type=str, help="Caminho de arquivo contendo o corpo da nota")
    nc_clock = nc.add_mutually_exclusive_group()
    nc_clock.add_argument("--pow", action="store_true", default=True, help="Modo Proof-of-Work (aquece árvore pai)")
    nc_clock.add_argument("--preserve-time", action="store_true", help="Modo manutenção sem aquecer")

    # note update
    nu = note_sub.add_parser("update", help="Atualiza propriedades ou corpo de uma nota existente")
    nu.add_argument("target", help="Nome ou [[Wikilink]] ou caminho da nota")
    nu.add_argument("--props", type=str, help="JSON de propriedades a atualizar")
    nu.add_argument("--append-body", type=str, help="Texto a adicionar ao corpo da nota")
    nu.add_argument("--append-body-file", type=str, help="Arquivo com texto a adicionar ao corpo")
    nu_clock = nu.add_mutually_exclusive_group()
    nu_clock.add_argument("--pow", action="store_true", default=True, help="Modo Proof-of-Work (atualiza Updated/mtime e aquece)")
    nu_clock.add_argument("--preserve-time", action="store_true", help="Modo manutenção (preserva os.utime)")

    # note progress
    np = note_sub.add_parser("progress", help="Atualiza Current e Progress em Livros, Cursos, Metas ou Métricas")
    np.add_argument("target", help="Nome ou [[Wikilink]] da nota")
    np_grp = np.add_mutually_exclusive_group(required=True)
    np_grp.add_argument("--add", type=float, help="Valor a somar ao Current atual")
    np_grp.add_argument("--set", dest="set_val", type=float, help="Novo valor absoluto para Current")
    np_clock = np.add_mutually_exclusive_group()
    np_clock.add_argument("--pow", action="store_true", default=True, help="Modo Proof-of-Work")
    np_clock.add_argument("--preserve-time", action="store_true", help="Preserva os.utime")
    np.add_argument("--log", "--entry", dest="log_entry", type=str, help="Registro textual adicionado à seção **Timeline:** da nota")

    # note validate
    nv = note_sub.add_parser("validate", help="Valida frontmatter, enums, Parent 3NF e formatação Anti-Setext")
    nv.add_argument("target", help="Nome ou [[Wikilink]] ou caminho da nota")
    nv.add_argument("--fix", action="store_true", help="Corrige automaticamente delimitador YAML e Anti-Setext")
    nv_clock = nv.add_mutually_exclusive_group()
    nv_clock.add_argument("--preserve-time", action="store_true", default=True, help="Preserva os.utime ao corrigir")
    nv_clock.add_argument("--pow", action="store_true", help="Atualiza mtime ao corrigir")

    # 4. status
    sub.add_parser("status", help="Retorna estado instantâneo (<30ms) do dia no SQLite e Daily")

    # 5. shutdown
    p_shut = sub.add_parser("shutdown", help="Máquina de estados do Fechamento Noturno (clima, Anki, campos vazios e timeline)")
    p_shut.add_argument("--date", type=str, default=None, help="Data alvo opcional (YYYY-MM-DD)")

    # 5b. debrief
    p_deb = sub.add_parser("debrief", help="Etapa 2 do Shutdown: projeção 48h (Lag-1/Lag-2) e gráficos ASCII da Sprint")
    p_deb.add_argument("--dry-run-json", type=str, default=None, help="Simula fechamento em memória sem alterar a Daily no disco")
    p_deb.add_argument("--date", type=str, default=None, help="Data alvo opcional (YYYY-MM-DD)")

    # 6. weather-sync
    p_ws = sub.add_parser("weather-sync", help="Sincroniza os sensores meteorológicos env_* na Daily do dia")
    p_ws.add_argument("--force", action="store_true", help="Força a sobrescrita de env_weather mesmo se já preenchido")

    # 7. doctor
    p_doc = sub.add_parser("doctor", help="Audita sintaxe Python, orçamentos de tamanho Markdown, paridade das 20 classes e registra evoluções")
    p_doc.add_argument("--log-evolution", type=str, help="Registra um marco de evolução na tabela evolution_log se todos os testes passarem")
    p_doc.add_argument("--component", type=str, default="kernel", help="Componente evoluído (ex: kernel, sop_01, core, vault)")
    p_doc.add_argument("--type", dest="change_type", type=str, default="evolution", help="Tipo de mudança (ex: evolution, bugfix, dry_refactor)")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "boot":
        return cmd_boot(args)
    if args.command == "ingest":
        return cmd_ingest(args)
    if args.command == "note":
        return cmd_note(args)
    if args.command == "status":
        return cmd_status(args)
    if args.command == "shutdown":
        return cmd_shutdown(args)
    if args.command == "debrief":
        return cmd_debrief(args)
    if args.command == "weather-sync":
        return cmd_weather_sync(args)
    if args.command == "doctor":
        return cmd_doctor(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
