"""
core/db.py — Gerenciador de Memória Transacional SQLite WAL (tyler_memory.db)
=============================================================================
Governa a persistência atômica de eventos episódicos do dia (day_events),
histórico biometeorológico (weather_log) e eventos termodinâmicos (kinetic_events),
além de manter o espelho legível em state/today_stream.md.
"""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import SQLITE_DB_PATH, STATE_DIR, TODAY_STREAM_PATH, VALID_EVENT_CATEGORIES

DAYS_PT: Dict[int, str] = {
    0: "Segunda-feira",
    1: "Terça-feira",
    2: "Quarta-feira",
    3: "Quinta-feira",
    4: "Sexta-feira",
    5: "Sábado",
    6: "Domingo",
}


def get_connection(db_path: Path = SQLITE_DB_PATH) -> sqlite3.Connection:
    """Abre conexão SQLite configurada em modo WAL (Write-Ahead Logging) para concorrência segura."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def init_db(db_path: Path = SQLITE_DB_PATH) -> None:
    """Cria as tabelas canônicas se não existirem e migra eventos existentes do today_stream.md."""
    conn = get_connection(db_path)
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS day_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                category TEXT NOT NULL,
                summary TEXT NOT NULL,
                metrics_delta_json TEXT DEFAULT '{}',
                entities_woken_json TEXT DEFAULT '[]'
            );
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_day_events_date ON day_events(date);
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS weather_log (
                date TEXT PRIMARY KEY,
                env_weather TEXT,
                env_temp_min REAL,
                env_temp_max REAL,
                env_humidity_avg INTEGER,
                env_pressure_delta REAL,
                env_daylight_h REAL,
                env_aqi_pollen INTEGER,
                last_sync TEXT
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS kinetic_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                note_name TEXT NOT NULL,
                action TEXT NOT NULL,
                details TEXT DEFAULT ''
            );
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_kinetic_timestamp ON kinetic_events(timestamp);
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS evolution_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                component TEXT NOT NULL,
                change_type TEXT NOT NULL,
                summary TEXT NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS morning_handover (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                note TEXT NOT NULL,
                resolved INTEGER DEFAULT 0
            );
            """
        )
        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_morning_handover_resolved ON morning_handover(resolved);
            """
        )

        # Verifica se precisamos hidratar o banco com os registros já presentes em today_stream.md
        cur = conn.execute("SELECT COUNT(*) AS cnt FROM day_events;")
        row = cur.fetchone()
        if row and row["cnt"] == 0 and TODAY_STREAM_PATH.exists():
            _bootstrap_from_today_stream(conn, TODAY_STREAM_PATH)
    conn.close()


def _infer_category_from_tag(tag: str) -> str:
    """Mapeia tags antigas do today_stream.md para as 7 categorias canônicas."""
    t = tag.lower()
    if any(k in t for k in ["disciplina", "foco", "alerta", "habito", "rotina", "reflexao"]):
        return "temperance"
    if any(k in t for k in ["bio", "sono", "treino", "habito", "hábito", "farmaco", "fármaco", "nutri"]):
        return "bio"
    if any(k in t for k in ["estudo", "library", "cinema", "zettel", "academy", "ontology", "livro", "anki", "rd"]):
        return "study"
    if any(k in t for k in ["psique", "filosofia", "epifania", "desabafo", "sincro", "decreto"]):
        return "thought"
    if any(k in t for k in ["studio", "swipe", "criativo"]):
        return "studio"
    if any(k in t for k in ["venture", "projeto", "parceria", "arquit", "engenharia", "work", "foco"]):
        return "work"
    return "system"


def _bootstrap_from_today_stream(conn: sqlite3.Connection, stream_path: Path) -> None:
    """Importa eventos históricos de state/today_stream.md na inicialização do banco."""
    try:
        text = stream_path.read_text(encoding="utf-8")
    except Exception:
        return

    current_date: Optional[str] = None
    header_re = re.compile(r"\*\*Eventos de Hoje \((\d{2})-(\d{2})-(\d{4})")
    event_re = re.compile(r"^-\s*\[(\d{2}:\d{2}(?::\d{2})?)\]\s*\[([^\]]+)\]\s*(.+)$")

    for line in text.splitlines():
        line_s = line.strip()
        m_hdr = header_re.search(line_s)
        if m_hdr:
            dd, mm, yyyy = m_hdr.group(1), m_hdr.group(2), m_hdr.group(3)
            current_date = f"{yyyy}-{mm}-{dd}"
            continue

        if current_date and line_s.startswith("- ["):
            m_ev = event_re.match(line_s)
            if m_ev:
                raw_time = m_ev.group(1)
                if len(raw_time) == 5:
                    raw_time += ":00"
                raw_tag = m_ev.group(2)
                summary = f"[{raw_tag}] {m_ev.group(3)}"
                cat = _infer_category_from_tag(raw_tag)
                conn.execute(
                    """
                    INSERT INTO day_events (date, time, category, summary, metrics_delta_json, entities_woken_json)
                    VALUES (?, ?, ?, ?, '{}', '[]')
                    """,
                    (current_date, raw_time, cat, summary),
                )


def record_day_event(
    category: str,
    summary: str,
    metrics_delta: Optional[Dict[str, Any]] = None,
    entities_woken: Optional[List[str]] = None,
    dt: Optional[datetime] = None,
    mirror_stream: bool = True,
) -> int:
    """
    Grava um evento episódico na tabela day_events e espelha imediatamente
    no state/today_stream.md para leitura humana no VS Code / Obsidian.
    """
    init_db()
    now = dt or datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    cat = category.lower().strip()
    if cat not in VALID_EVENT_CATEGORIES:
        cat = "system"

    metrics_json = json.dumps(metrics_delta or {}, ensure_ascii=False)
    woken_json = json.dumps(entities_woken or [], ensure_ascii=False)

    conn = get_connection()
    with conn:
        cur = conn.execute(
            """
            INSERT INTO day_events (date, time, category, summary, metrics_delta_json, entities_woken_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (date_str, time_str, cat, summary.strip(), metrics_json, woken_json),
        )
        event_id = int(cur.lastrowid or 0)
    conn.close()

    if mirror_stream:
        append_to_today_stream(now, cat, summary.strip(), metrics_delta, entities_woken)

    return event_id


def append_to_today_stream(
    dt: datetime,
    category: str,
    summary: str,
    metrics_delta: Optional[Dict[str, Any]] = None,
    entities_woken: Optional[List[str]] = None,
) -> None:
    """Mantém o arquivo state/today_stream.md sincronizado com o evento recém-inserido no SQLite."""
    dd_mm_yyyy = dt.strftime("%d-%m-%Y")
    day_name = DAYS_PT.get(dt.weekday(), "Dia")
    section_header = f"**Eventos de Hoje ({dd_mm_yyyy} - {day_name}):**"
    hh_mm = dt.strftime("%H:%M")

    extras: List[str] = []
    if metrics_delta:
        kv_str = ", ".join(f"{k}={v}" for k, v in metrics_delta.items())
        extras.append(f"metrics: {kv_str}")
    if entities_woken:
        w_str = ", ".join(entities_woken)
        extras.append(f"woken: {w_str}")

    suffix = f" ({' | '.join(extras)})" if extras else ""
    cat_tag = category.upper()
    if summary.startswith("["):
        entry_line = f"- [{hh_mm}] {summary}{suffix}"
    else:
        entry_line = f"- [{hh_mm}] [{cat_tag}] {summary}{suffix}"

    if not TODAY_STREAM_PATH.exists():
        now_fmt = dt.strftime("%d-%m-%Y %H:%M")
        base_content = (
            f"---\nCreated: {now_fmt}\nUpdated: {now_fmt}\nArea: Agents\n---\n\n"
            f"**GRAVADOR DE VOO DO DIA (EVENT BUS - TODAY STREAM)**\n\n"
            f"Espelho legível gerado automaticamente a partir do SQLite (`state/tyler_memory.db`).\n\n"
            f"---\n\n{section_header}\n{entry_line}\n"
        )
        TODAY_STREAM_PATH.write_text(base_content, encoding="utf-8")
        return

    content = TODAY_STREAM_PATH.read_text(encoding="utf-8")
    if section_header in content:
        if not content.endswith("\n"):
            content += "\n"
        content += f"{entry_line}\n"
    else:
        if not content.endswith("\n"):
            content += "\n"
        content += f"\n---\n\n{section_header}\n{entry_line}\n"

    TODAY_STREAM_PATH.write_text(content, encoding="utf-8")


def get_events_range(start_date_iso: str, end_date_iso: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retorna eventos de day_events entre start_date_iso e end_date_iso (inclusive) em ordem cronológica."""
    init_db()
    end_iso = end_date_iso or datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cur = conn.execute(
        """
        SELECT id, date, time, category, summary
        FROM day_events
        WHERE date >= ? AND date <= ?
        ORDER BY date ASC, time ASC, id ASC
        """,
        (start_date_iso, end_iso),
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_day_events(date_str: Optional[str] = None) -> List[Dict[str, Any]]:
    """Retorna todos os eventos do dia ordenados cronologicamente."""
    init_db()
    target_date = date_str or datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cur = conn.execute(
        """
        SELECT id, date, time, category, summary, metrics_delta_json, entities_woken_json
        FROM day_events
        WHERE date = ?
        ORDER BY time ASC, id ASC
        """,
        (target_date,),
    )
    rows = cur.fetchall()
    conn.close()

    results: List[Dict[str, Any]] = []
    for r in rows:
        try:
            m_delta = json.loads(r["metrics_delta_json"] or "{}")
        except Exception:
            m_delta = {}
        try:
            e_woken = json.loads(r["entities_woken_json"] or "[]")
        except Exception:
            e_woken = []
        results.append(
            {
                "id": r["id"],
                "date": r["date"],
                "time": r["time"],
                "category": r["category"],
                "summary": r["summary"],
                "metrics_delta": m_delta,
                "entities_woken": e_woken,
            }
        )
    return results


def record_weather_log(
    date_str: str,
    env_weather: str,
    env_temp_min: float,
    env_temp_max: float,
    env_humidity_avg: int,
    env_pressure_delta: float,
    env_daylight_h: float,
    env_aqi_pollen: Optional[int] = None,
) -> None:
    """Salva ou atualiza o registro meteorológico diário na tabela weather_log."""
    init_db()
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    with conn:
        conn.execute(
            """
            INSERT INTO weather_log (
                date, env_weather, env_temp_min, env_temp_max,
                env_humidity_avg, env_pressure_delta, env_daylight_h,
                env_aqi_pollen, last_sync
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(date) DO UPDATE SET
                env_weather = excluded.env_weather,
                env_temp_min = excluded.env_temp_min,
                env_temp_max = excluded.env_temp_max,
                env_humidity_avg = excluded.env_humidity_avg,
                env_pressure_delta = excluded.env_pressure_delta,
                env_daylight_h = excluded.env_daylight_h,
                env_aqi_pollen = COALESCE(excluded.env_aqi_pollen, weather_log.env_aqi_pollen),
                last_sync = excluded.last_sync
            """,
            (
                date_str,
                env_weather,
                env_temp_min,
                env_temp_max,
                env_humidity_avg,
                env_pressure_delta,
                env_daylight_h,
                env_aqi_pollen,
                now_iso,
            ),
        )
    conn.close()


def get_weather_log(date_str: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Retorna os dados climáticos salvos para a data solicitada."""
    init_db()
    target_date = date_str or datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cur = conn.execute("SELECT * FROM weather_log WHERE date = ?", (target_date,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def record_kinetic_event(note_name: str, action: str, details: str = "") -> int:
    """Registra uma transição termodinâmica (wake | pause | done | progress) em kinetic_events."""
    init_db()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    with conn:
        cur = conn.execute(
            """
            INSERT INTO kinetic_events (timestamp, note_name, action, details)
            VALUES (?, ?, ?, ?)
            """,
            (ts, note_name, action, details),
        )
        kid = int(cur.lastrowid or 0)
    conn.close()
    return kid


def get_kinetic_events_for_date(date_str: Optional[str] = None) -> List[Dict[str, Any]]:
    """Lista todas as notas tocadas/aquecidas/pausadas na data especificada (YYYY-MM-DD)."""
    init_db()
    target_date = date_str or datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cur = conn.execute(
        """
        SELECT id, timestamp, note_name, action, details
        FROM kinetic_events
        WHERE timestamp LIKE ?
        ORDER BY timestamp ASC, id ASC
        """,
        (f"{target_date}%",),
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def record_evolution_log(summary: str, component: str = "kernel", change_type: str = "evolution") -> int:
    """Registra uma evolução arquitetural na tabela evolution_log do SQLite."""
    init_db()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    with conn:
        cur = conn.execute(
            """
            INSERT INTO evolution_log (timestamp, component, change_type, summary)
            VALUES (?, ?, ?, ?)
            """,
            (ts, component, change_type, summary.strip()),
        )
        ev_id = int(cur.lastrowid or 0)
    conn.close()
    return ev_id


def get_recent_evolutions(limit: int = 5) -> List[Dict[str, Any]]:
    """Retorna os últimos registros de evolução do Kernel."""
    init_db()
    conn = get_connection()
    cur = conn.execute(
        """
        SELECT id, timestamp, component, change_type, summary
        FROM evolution_log
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def record_handover(note: str) -> int:
    """Registra uma pendência na fila morning_handover para ser cobrada obrigatoriamente no próximo boot."""
    init_db()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    with conn:
        cur = conn.execute(
            """
            INSERT INTO morning_handover (created_at, note, resolved)
            VALUES (?, ?, 0)
            """,
            (ts, note.strip()),
        )
        hid = int(cur.lastrowid or 0)
    conn.close()
    return hid


def get_pending_handovers() -> List[Dict[str, Any]]:
    """Retorna todas as pendências não resolvidas (resolved = 0) de handover matinal."""
    init_db()
    conn = get_connection()
    cur = conn.execute(
        """
        SELECT id, created_at, note, resolved
        FROM morning_handover
        WHERE resolved = 0
        ORDER BY id ASC
        """
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_boot_handovers(stale_hours: int = 48) -> Dict[str, Any]:
    """Separa handovers ativos (<= stale_hours) dos obsoletos (> stale_hours) para evitar poluição no boot."""
    rows = get_pending_handovers()
    now = datetime.now()
    active: List[Dict[str, Any]] = []
    stale_ids: List[int] = []
    stale_previews: List[str] = []
    oldest_stale: Optional[str] = None

    for r in rows:
        is_stale = False
        created_str = str(r.get("created_at") or "").strip()
        if created_str:
            try:
                created_dt = datetime.strptime(created_str, "%Y-%m-%d %H:%M:%S")
                age_h = (now - created_dt).total_seconds() / 3600.0
                if age_h > stale_hours:
                    is_stale = True
            except ValueError:
                pass
        if is_stale:
            stale_ids.append(int(r["id"]))
            if oldest_stale is None:
                oldest_stale = created_str
            note_short = str(r.get("note") or "").strip()
            if len(note_short) > 90:
                note_short = note_short[:87] + "..."
            stale_previews.append(f"#{r['id']}: {note_short}")
        else:
            active.append({"id": r["id"], "created_at": created_str, "note": r["note"]})

    stale_summary: Optional[Dict[str, Any]] = None
    if stale_ids:
        stale_summary = {
            "count": len(stale_ids),
            "ids": stale_ids,
            "oldest_at": oldest_stale,
            "preview": stale_previews[:5],
        }
    return {"active": active, "stale_handovers": stale_summary}


def resolve_handover(target: str = "all", stale_hours: int = 48) -> int:
    """Marca pendências de handover como resolvidas ('all', 'stale', ID único ou IDs separados por vírgula)."""
    init_db()
    t_str = str(target).strip().lower()
    conn = get_connection()
    with conn:
        if t_str in ("all", "*"):
            cur = conn.execute("UPDATE morning_handover SET resolved = 1 WHERE resolved = 0")
            count = cur.rowcount
        elif t_str == "stale":
            rows = conn.execute("SELECT id, created_at FROM morning_handover WHERE resolved = 0").fetchall()
            now = datetime.now()
            to_resolve: List[int] = []
            for r in rows:
                try:
                    c_dt = datetime.strptime(str(r["created_at"]), "%Y-%m-%d %H:%M:%S")
                    if (now - c_dt).total_seconds() / 3600.0 > stale_hours:
                        to_resolve.append(int(r["id"]))
                except Exception:
                    continue
            if to_resolve:
                placeholders = ",".join("?" for _ in to_resolve)
                cur = conn.execute(
                    f"UPDATE morning_handover SET resolved = 1 WHERE id IN ({placeholders})",
                    tuple(to_resolve),
                )
                count = cur.rowcount
            else:
                count = 0
        else:
            raw_parts = [p.strip() for p in t_str.split(",") if p.strip()]
            ids: List[int] = []
            valid_ints = True
            for p in raw_parts:
                try:
                    ids.append(int(p))
                except ValueError:
                    valid_ints = False
                    break
            if valid_ints and ids:
                placeholders = ",".join("?" for _ in ids)
                cur = conn.execute(
                    f"UPDATE morning_handover SET resolved = 1 WHERE id IN ({placeholders})",
                    tuple(ids),
                )
                count = cur.rowcount
            else:
                cur = conn.execute("UPDATE morning_handover SET resolved = 1 WHERE resolved = 0")
                count = cur.rowcount
    conn.close()
    return count

