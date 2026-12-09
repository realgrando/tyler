#!/usr/bin/env python3
"""
Tyler Daily Telemetry & Predictive Insights (v5.0)
Motor enxuto, determinístico e ultrarrápido focado exclusivamente nas Daily Notes.
Lê o YAML frontmatter (schema v5.0 com suporte a histórico legado unificado via LEGACY_BRIDGE),
suporta nomes de arquivo DD-MM-YYYY.md e date: YYYY-MM-DD no frontmatter,
calcula médias móveis (7d / 30d), anomalias de desvio padrão (z-score),
e correlações preditivas de causa e efeito (Lag 1: Ontem -> Hoje).
Gera relatórios executivos direto no CLI do terminal e payload estruturado JSON.
"""

import os
import sys
import re
import json
import math
import sqlite3
import argparse
import datetime
from pathlib import Path
from collections import defaultdict
import numpy as np

JOURNAL_DIR = os.path.join(os.environ.get("TYLER_VAULT_PATH", os.path.expanduser("~/Documents/Obsidian Vault")), "Central/Personal/Journal")
if not os.path.exists(JOURNAL_DIR):
    JOURNAL_DIR = os.path.join(os.environ.get("TYLER_VAULT_PATH", os.path.expanduser("~/Documents/Obsidian Vault")), "Central/Pessoal/Journal")
DB_PATH = os.environ.get("TYLER_GRAPH_DB", os.path.expanduser("~/.agents/context/vault_deep_graph.sqlite"))
STATE_DIR = os.path.join(os.environ.get("TYLER_SKILL_DIR", os.path.expanduser("~/.agents/skills/tyler")), "state")
CACHE_FILE = os.path.join(STATE_DIR, "daily_telemetry_cache.json")

# -----------------------------------------------------------------------------
# Dicionário Canônico de Propriedades da Daily (v5.0)
# -----------------------------------------------------------------------------
DAILY_PROPERTIES = {
    # 1. Ambiente & Exógeno (env_)
    "env_temp_min": {"label": "Temp. Mínima", "domain": "env", "unit": "°C", "polarity": "neutral"},
    "env_temp_max": {"label": "Temp. Máxima", "domain": "env", "unit": "°C", "polarity": "neutral"},
    "env_humidity_avg": {"label": "Umidade Média", "domain": "env", "unit": "%", "polarity": "neutral"},
    "env_pressure_delta": {"label": "Delta Barométrico (24h)", "domain": "env", "unit": "hPa", "polarity": "neutral"},
    "env_daylight_h": {"label": "Fotoperíodo Solar", "domain": "env", "unit": "h", "polarity": "positive"},
    "env_work_alone": {"label": "Trabalho Isolado no QG", "domain": "env", "unit": "bool", "polarity": "positive"},
    "env_social_exposure": {"label": "Exposição Social / Ruído", "domain": "env", "unit": "/5", "polarity": "negative"},

    # 2. Biologia, Fisiologia & Sono (bio_)
    "bio_sleep_hours": {"label": "Sono (Horas)", "domain": "bio", "unit": "h", "polarity": "target", "target": (7.0, 8.5)},
    "bio_sleep_quality": {"label": "Qualidade do Sono", "domain": "bio", "unit": "/5", "polarity": "positive"},
    "bio_sleep_inertia": {"label": "Inércia ao Acordar", "domain": "bio", "unit": "/5", "polarity": "negative"},
    "bio_sleep_interruptions": {"label": "Microdespertares", "domain": "bio", "unit": "x", "polarity": "negative"},
    "bio_weight": {"label": "Peso Corporal", "domain": "bio", "unit": "kg", "polarity": "neutral"},
    "bio_training_load": {"label": "Carga do Treino", "domain": "bio", "unit": "/5", "polarity": "positive"},
    "bio_skin_barrier": {"label": "Barreira Cutânea", "domain": "bio", "unit": "/5", "polarity": "positive"},
    "bio_gut_state": {"label": "Estado Intestinal", "domain": "bio", "unit": "/5", "polarity": "positive"},
    "bio_discomfort": {"label": "Desconforto Físico / Dor", "domain": "bio", "unit": "/5", "polarity": "negative"},
    "bio_caffeine_doses": {"label": "Doses de Cafeína", "domain": "bio", "unit": "un", "polarity": "neutral"},
    "bio_late_caffeine": {"label": "Cafeína Tardia (>14h)", "domain": "bio", "unit": "bool", "polarity": "negative"},
    "bio_alcohol": {"label": "Consumo de Álcool", "domain": "bio", "unit": "bool", "polarity": "negative"},

    # 3. Execução, Engenharia & Trabalho (exec_)
    "exec_deep_work_h": {"label": "Deep Work (Forest)", "domain": "exec", "unit": "h", "polarity": "positive"},
    "exec_screen_time_h": {"label": "Tempo de Tela Mobile", "domain": "exec", "unit": "h", "polarity": "negative"},
    "exec_cognitive_load": {"label": "Carga Cognitiva", "domain": "exec", "unit": "/5", "polarity": "neutral"},
    "exec_flow_state": {"label": "Estado de Flow", "domain": "exec", "unit": "/5", "polarity": "positive"},
    "exec_fragmentation": {"label": "Fragmentação do Dia", "domain": "exec", "unit": "/5", "polarity": "negative"},
    "exec_external_friction": {"label": "Atrito Externo", "domain": "exec", "unit": "/5", "polarity": "negative"},
    "exec_procrastination": {"label": "Procrastinação", "domain": "exec", "unit": "/5", "polarity": "negative"},
    "exec_batching_kept": {"label": "Micro-Ativação / Limpar Mesa", "domain": "exec", "unit": "bool", "polarity": "positive"},
    "exec_shipped": {"label": "Deploy / Entrega Tangível", "domain": "exec", "unit": "bool", "polarity": "positive"},
    "exec_leverage": {"label": "Alavancagem Estratégica", "domain": "exec", "unit": "/5", "polarity": "positive"},

    # 4. Síntese Polímata & Repertório (poly_)
    "poly_depth": {"label": "Profundidade de Estudo", "domain": "poly", "unit": "/3", "polarity": "positive"},
    "poly_cross_pollination": {"label": "Bisociação Polímata", "domain": "poly", "unit": "bool", "polarity": "positive"},
    "poly_hyperfocus_pull": {"label": "Puxão de Hiperfoco Paralelo", "domain": "poly", "unit": "/5", "polarity": "negative"},

    # 5. Psicologia, Disciplina & Afeto (cog_)
    "cog_day_rating": {"label": "Avaliação Global do Dia", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_mood": {"label": "Humor / Valência", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_energy": {"label": "Energia / Disposição", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_drive": {"label": "Drive / Sangue no Olho", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_competence": {"label": "Autoeficácia Técnica", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_confidence": {"label": "Confiança de Leão", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_clarity": {"label": "Clareza Mental", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_ram_load": {"label": "Carga de RAM Mental", "domain": "cog", "unit": "/5", "polarity": "negative"},
    "cog_autonomy": {"label": "Autonomia Percebida", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_temperance": {"label": "Disciplina / Autodomínio", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_craving": {"label": "Fissura / Craving", "domain": "cog", "unit": "/5", "polarity": "negative"},
    "cog_anxiety": {"label": "Ansiedade / Tensão", "domain": "cog", "unit": "/5", "polarity": "negative"},
    "cog_rumination": {"label": "Ruminação Mental", "domain": "cog", "unit": "/5", "polarity": "negative"},
    "cog_validation_hunger": {"label": "Fome de Validação / Ego", "domain": "cog", "unit": "/5", "polarity": "negative"},
    "cog_social_battery": {"label": "Bateria Social", "domain": "cog", "unit": "/5", "polarity": "positive"},
    "cog_hunger": {"label": "Apetite / Fome", "domain": "cog", "unit": "/5", "polarity": "neutral"},
    "cog_libido": {"label": "Libido / Voltagem", "domain": "cog", "unit": "/5", "polarity": "neutral"},

    # 6. Hábitos & Entropia Comportamental (h_ / bh_)
    "h_clean_diet": {"label": "Dieta Limpa", "domain": "h", "unit": "bool", "polarity": "positive"},
    "h_nutrition_goal": {"label": "Meta de Proteína/Calorias", "domain": "h", "unit": "bool", "polarity": "positive"},
    "h_water_goal": {"label": "Meta de Hidratação", "domain": "h", "unit": "bool", "polarity": "positive"},
    "h_creatine": {"label": "Creatina Ingerida", "domain": "h", "unit": "bool", "polarity": "positive"},
    "h_sunlight_am": {"label": "Luz Solar Matinal", "domain": "h", "unit": "bool", "polarity": "positive"},
    "h_clean_qg": {"label": "QG em Ordem Estética", "domain": "h", "unit": "bool", "polarity": "positive"},
    "h_spiritual_anchor": {"label": "Âncora Espiritual", "domain": "h", "unit": "bool", "polarity": "positive"},
    "h_wind_down": {"label": "Wind Down Noturno", "domain": "h", "unit": "bool", "polarity": "positive"},
    "bh_cheap_dopamine": {"label": "Dopamina Barata (Reels/Feeds)", "domain": "bh", "unit": "/5", "polarity": "negative"},
    "bh_shiny_object": {"label": "Desvio de Prioridade (Shiny Object)", "domain": "bh", "unit": "bool", "polarity": "negative"},
    "bh_temperance_breach": {"label": "Quebra de Disciplina", "domain": "bh", "unit": "bool", "polarity": "negative"},
}

# Ponte inteligente com chaves legadas (v1/v3) do Vault para enriquecer a base histórica
LEGACY_BRIDGE = {
    "Sleep_Hours": "bio_sleep_hours",
    "Sleep_Quality": "bio_sleep_quality",
    "Mood": "cog_mood",
    "Energy_Level": "cog_energy",
    "cog_energy_morning": "cog_energy",
    "cog_dopamine_craving": "cog_craving",
    "cog_stoic_calm": "cog_temperance",
    "exec_friction": "exec_external_friction",
    "bh_procrastination": "exec_procrastination",
    "h_sunlight": "h_sunlight_am",
    "H_Sunlight": "h_sunlight_am",
    "Deep_Work": "exec_deep_work_h",
    "Screen_Time": "exec_screen_time_h",
}

# -----------------------------------------------------------------------------
# Parser e Normalizador de Tipos
# -----------------------------------------------------------------------------
def parse_scalar(val, key: str = ""):
    if val is None:
        return None
    if isinstance(val, list):
        if key == "bh_temperance_breach":
            return 0.0 if len(val) == 0 else 1.0
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, bool):
        return 1.0 if val else 0.0

    s = str(val).strip()
    if key == "bh_temperance_breach":
        if s in ("", "null", "~"):
            return None
        inner = s.strip("[]").strip()
        return 0.0 if not inner else 1.0
    if not s or s.lower() in ("null", "~", ""):
        return None

    # Mapeamento ordinal para poly_depth (none: 0.0, consumption: 1.0, practice: 2.0, creation: 3.0)
    if key == "poly_depth" or s.lower() in ("consumption", "practice", "creation"):
        depth_map = {"none": 0.0, "consumption": 1.0, "practice": 2.0, "creation": 3.0}
        if s.lower() in depth_map:
            return depth_map[s.lower()]

    if s.lower() in ("none",):
        return None

    if s.lower() in ("true", "sim", "yes", "pago", "ok", "[x]"):
        return 1.0
    if s.lower() in ("false", "não", "nao", "no", "[ ]"):
        return 0.0

    # Decodificar emojis (estrelas ou gotas)
    if any(ord(c) > 1000 for c in s):
        stars = sum(1 for c in s if c in "⭐🌟★")
        if stars > 0:
            return float(min(stars, 5))
        drops = sum(1 for c in s if c in "🩸💧🔥⚡")
        if drops > 0:
            return float(min(drops, 5))

    # Frações (ex: 4/5)
    m_frac = re.match(r"^(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)$", s)
    if m_frac:
        num, den = float(m_frac.group(1)), float(m_frac.group(2))
        return (num / den * 5.0) if den == 10 else num

    # Horário (ex: "07:30" -> 7.5)
    m_time = re.match(r"^(\d{1,2}):(\d{2})$", s)
    if m_time:
        h, m = int(m_time.group(1)), int(m_time.group(2))
        return round(h + m / 60.0, 2)

    # Duração (ex: "1h 30m" -> 1.5)
    m_dur = re.match(r"^(?:(\d+(?:\.\d+)?)\s*h(?:oras?)?)?\s*(?:(\d+)\s*m(?:in)?)?$", s, re.IGNORECASE)
    if m_dur and (m_dur.group(1) or m_dur.group(2)):
        h = float(m_dur.group(1)) if m_dur.group(1) else 0.0
        m = float(m_dur.group(2)) if m_dur.group(2) else 0.0
        return round(h + m / 60.0, 2)

    # Número simples
    try:
        clean = re.sub(r"[^\d\.\-]", "", s)
        if clean:
            return float(clean)
    except ValueError:
        pass

    return None


def extract_frontmatter(file_path: Path):
    try:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return {}
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    raw_yaml = parts[1]
    props = {}
    cur_list_key = None
    cur_list_items = []
    for raw_line in raw_yaml.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if cur_list_key and raw_line.startswith((" ", "\t")) and stripped.startswith("- "):
            cur_list_items.append(stripped[2:].strip().strip('"').strip("'"))
            continue
        if cur_list_key:
            if cur_list_items:
                props[cur_list_key] = "[" + ",".join(cur_list_items) + "]"
            cur_list_key = None
            cur_list_items = []
        if ":" in stripped:
            k, v = stripped.split(":", 1)
            k_clean = k.strip()
            v_clean = v.strip()
            if v_clean == "":
                cur_list_key = k_clean
                cur_list_items = []
            props[k_clean] = v_clean.strip('"').strip("'")
    if cur_list_key and cur_list_items:
        props[cur_list_key] = "[" + ",".join(cur_list_items) + "]"
    return props


def resolve_iso_date(file_path: Path, raw_props: dict):
    """Extrai a data ISO YYYY-MM-DD do frontmatter `date` ou do nome do arquivo (DD-MM-YYYY ou YYYY-MM-DD)."""
    fm_date = raw_props.get("date", "").strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", fm_date):
        return fm_date
    m_dmy = re.match(r"^(\d{2})-(\d{2})-(\d{4})$", file_path.stem)
    if m_dmy:
        return f"{m_dmy.group(3)}-{m_dmy.group(2)}-{m_dmy.group(1)}"
    m_ymd = re.search(r"(\d{4}-\d{2}-\d{2})", file_path.stem)
    if m_ymd:
        return m_ymd.group(1)
    return None


# -----------------------------------------------------------------------------
# Ingestão das Dailies (SQLite Histórico + Filesystem Live v5.0)
# -----------------------------------------------------------------------------
def load_all_dailies():
    """
    Carrega todas as Dailies do Journal, unificando SQLite histórico e arquivos live do filesystem
    (tanto DD-MM-YYYY.md quanto YYYY-MM-DD.md) via LEGACY_BRIDGE.
    Retorna:
      data_by_date: { 'YYYY-MM-DD': { 'prop_key': float_value, ... } }
      sorted_dates: lista ordenada de strings 'YYYY-MM-DD'
    """
    data_by_date = defaultdict(dict)
    journal_path = Path(JOURNAL_DIR)
    if not journal_path.exists():
        return {}, []

    # 1. Base histórica do SQLite (se disponível)
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("""
                SELECT ref_date, prop_key, val_num 
                FROM fact_properties 
                WHERE class IN ('classDaily', 'daily') AND val_num IS NOT NULL AND ref_date IS NOT NULL
                ORDER BY ref_date ASC
            """)
            rows = cur.fetchall()
            conn.close()
            for r_date, p_key, val_num in rows:
                if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(r_date)):
                    continue
                target_key = LEGACY_BRIDGE.get(p_key, p_key)
                if target_key in DAILY_PROPERTIES:
                    v_clean = float(val_num)
                    if target_key == "bio_sleep_hours" and v_clean > 24.0:
                        v_clean = round(v_clean / 60.0, 2)
                    elif target_key in ("cog_day_rating", "cog_energy", "cog_mood", "cog_clarity") and v_clean > 5.0:
                        v_clean = round(v_clean / 2.0, 2)
                    data_by_date[r_date][target_key] = v_clean
        except Exception:
            pass

    # 2. Sempre varre o filesystem live em Central/Personal/Journal/ para sobrepor dados atualizados
    for f in journal_path.rglob("*.md"):
        raw_props = extract_frontmatter(f)
        if not raw_props:
            continue
        r_date = resolve_iso_date(f, raw_props)
        if not r_date:
            continue
        for k, raw_v in raw_props.items():
            target_key = LEGACY_BRIDGE.get(k, k)
            if target_key in DAILY_PROPERTIES:
                v_num = parse_scalar(raw_v, key=target_key)
                if v_num is not None:
                    if target_key == "bio_sleep_hours" and v_num > 24.0:
                        v_num = round(v_num / 60.0, 2)
                    elif target_key in ("cog_day_rating", "cog_energy", "cog_mood", "cog_clarity") and v_num > 5.0:
                        v_num = round(v_num / 2.0, 2)
                    data_by_date[r_date][target_key] = v_num

    # Remove datas de templates vazios de 2024/2025 onde apenas o default bh_temperance_breach: [] foi lido
    cleaned = {
        d: props
        for d, props in data_by_date.items()
        if any(k != "bh_temperance_breach" for k in props)
    }
    sorted_dates = sorted(cleaned.keys())
    return cleaned, sorted_dates


# -----------------------------------------------------------------------------
# Motor Estatístico: Médias, Anomalias e Predições (Lag 1)
# -----------------------------------------------------------------------------
def analyze_telemetry(data_by_date=None, sorted_dates=None):
    if data_by_date is None or sorted_dates is None:
        data_by_date, sorted_dates = load_all_dailies()
    if not sorted_dates:
        return {"error": "Nenhuma daily note encontrada."}

    today_str = datetime.date.today().isoformat()
    yesterday_str = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()

    # Última data registrada e penúltima
    last_registered_date = sorted_dates[-1]
    prev_date = sorted_dates[-2] if len(sorted_dates) > 1 else None

    # Séries temporais por propriedade
    series_by_prop = defaultdict(list)  # [(date, val)]
    for d in sorted_dates:
        for k, v in data_by_date[d].items():
            series_by_prop[k].append((d, v))

    # 1. Estatísticas por Propriedade (7d, 30d, média, desvio)
    stats_by_prop = {}
    anomalies = []

    last_7_dates = set(sorted_dates[-7:])
    last_30_dates = set(sorted_dates[-30:])

    for prop, records in series_by_prop.items():
        vals = [v for _, v in records]
        if not vals:
            continue
        vals_7d = [v for d, v in records if d in last_7_dates]
        vals_30d = [v for d, v in records if d in last_30_dates]

        avg_total = float(np.mean(vals))
        std_total = float(np.std(vals)) if len(vals) > 1 else 0.0
        avg_7d = float(np.mean(vals_7d)) if vals_7d else avg_total
        avg_30d = float(np.mean(vals_30d)) if vals_30d else avg_total

        meta = DAILY_PROPERTIES.get(prop, {"label": prop, "domain": "general", "unit": "", "polarity": "neutral"})

        val_today = data_by_date.get(today_str, {}).get(prop)
        val_yesterday = data_by_date.get(yesterday_str, {}).get(prop)
        # Último valor não-nulo da propriedade (evita que a Daily parcial de hoje zere anomalias de ontem)
        latest_date, val_latest = records[-1]
        try:
            age_days = (datetime.date.today() - datetime.date.fromisoformat(latest_date)).days
        except ValueError:
            age_days = 99

        # Cálculo do Z-score do último registro não-nulo recente (<= 2 dias)
        z_score = 0.0
        if std_total > 0.01 and val_latest is not None:
            z_score = round((val_latest - avg_total) / std_total, 2)
            if abs(z_score) >= 1.5 and age_days <= 2:
                direction = "acima" if z_score > 0 else "abaixo"
                polarity = meta.get("polarity", "neutral")
                severity = "alerta" if ((polarity == "negative" and z_score > 0) or (polarity == "positive" and z_score < 0)) else "destaque"
                anomalies.append({
                    "prop": prop,
                    "label": meta["label"],
                    "value": round(val_latest, 2),
                    "unit": meta["unit"],
                    "avg_30d": round(avg_30d, 2),
                    "z_score": z_score,
                    "direction": direction,
                    "severity": severity,
                    "date": latest_date
                })

        stats_by_prop[prop] = {
            "label": meta["label"],
            "domain": meta["domain"],
            "unit": meta["unit"],
            "polarity": meta.get("polarity", "neutral"),
            "val_today": val_today,
            "val_yesterday": val_yesterday,
            "val_latest": val_latest,
            "avg_7d": round(avg_7d, 2),
            "avg_30d": round(avg_30d, 2),
            "std": round(std_total, 2),
            "min": round(float(np.min(vals)), 2),
            "max": round(float(np.max(vals)), 2),
            "count": len(vals),
            "z_score": z_score,
        }

    # 2. Correlações & Predições de Causa e Efeito (Lag 1: T-1 -> T0)
    lag1_correlations = []
    prop_list = list(DAILY_PROPERTIES.keys())

    for i_x in range(len(prop_list)):
        px = prop_list[i_x]
        if px not in series_by_prop:
            continue
        for i_y in range(len(prop_list)):
            py = prop_list[i_y]
            if py not in series_by_prop:
                continue

            pairs_x = []
            pairs_y = []
            for d_idx in range(1, len(sorted_dates)):
                d_prev = sorted_dates[d_idx - 1]
                d_curr = sorted_dates[d_idx]
                val_prev = data_by_date[d_prev].get(px)
                val_curr = data_by_date[d_curr].get(py)
                if val_prev is not None and val_curr is not None:
                    pairs_x.append(val_prev)
                    pairs_y.append(val_curr)

            if len(pairs_x) >= 6:
                std_x = np.std(pairs_x)
                std_y = np.std(pairs_y)
                if std_x > 0.001 and std_y > 0.001:
                    r = float(np.corrcoef(pairs_x, pairs_y)[0, 1])
                    if not math.isnan(r) and abs(r) >= 0.30:
                        lbl_x = DAILY_PROPERTIES[px]["label"]
                        lbl_y = DAILY_PROPERTIES[py]["label"]
                        
                        if r > 0:
                            insight = f"Quando '{lbl_x}' aumenta ontem, '{lbl_y}' tende a aumentar hoje (+{r:.2f})."
                        else:
                            insight = f"Quando '{lbl_x}' aumenta ontem, '{lbl_y}' tende a cair hoje ({r:.2f})."

                        lag1_correlations.append({
                            "prop_x": px,
                            "label_x": lbl_x,
                            "prop_y": py,
                            "label_y": lbl_y,
                            "r": round(r, 2),
                            "abs_r": abs(round(r, 2)),
                            "samples": len(pairs_x),
                            "insight": insight
                        })

    lag1_correlations.sort(key=lambda x: x["abs_r"], reverse=True)

    # 3. Predição Específica para Hoje (com base nos dados de Ontem)
    today_predictions = []
    yesterday_data = data_by_date.get(yesterday_str, {})
    if not yesterday_data and prev_date:
        yesterday_data = data_by_date.get(prev_date, {})

    for corr in lag1_correlations[:10]:
        px = corr["prop_x"]
        py = corr["prop_y"]
        r = corr["r"]
        val_yest = yesterday_data.get(px)
        if val_yest is not None and px in stats_by_prop:
            avg_x = stats_by_prop[px]["avg_30d"]
            std_x = stats_by_prop[px]["std"]
            delta = val_yest - avg_x
            if abs(delta) >= (0.5 * std_x if std_x > 0 else 0.5):
                lbl_x = corr["label_x"]
                lbl_y = corr["label_y"]
                pol_y = DAILY_PROPERTIES[py]["polarity"]
                
                direction_y = "aumento" if (delta * r > 0) else "redução"
                is_favorable = (pol_y == "positive" and direction_y == "aumento") or (pol_y == "negative" and direction_y == "redução")
                
                today_predictions.append({
                    "cause": f"Ontem: {lbl_x} = {val_yest} (vs média {avg_x})",
                    "effect": f"Efeito esperado em {lbl_y}: probabilidade de {direction_y}.",
                    "correlation_r": r,
                    "is_favorable": is_favorable,
                    "target_prop": py
                })

    # Parecer Executivo do Tyler em Linguagem Natural
    diagnostics = []
    
    sleep_h = stats_by_prop.get("bio_sleep_hours", {}).get("val_latest")
    sleep_q = stats_by_prop.get("bio_sleep_quality", {}).get("val_latest")
    if sleep_h is not None:
        if sleep_h >= 7.0 and (sleep_q or 3) >= 3:
            diagnostics.append(f"Base biológica sólida: sono de {sleep_h}h com qualidade {sleep_q or '-'}/5 sustenta boa cognição.")
        elif sleep_h < 6.5:
            diagnostics.append(f"Atenção biológica: sono restrito ({sleep_h}h). Risco de fadiga à tarde e fissura por dopamina.")

    screen_h = stats_by_prop.get("exec_screen_time_h", {}).get("val_latest")
    if screen_h is not None and screen_h > 4.5:
        diagnostics.append(f"Exposição a telas elevada ({screen_h}h) gera dispersão na clareza mental do dia seguinte.")

    if today_predictions:
        top_pred = today_predictions[0]
        diagnostics.append(f"Vetor do dia: {top_pred['effect']}")

    executive_insight = " ".join(diagnostics) if diagnostics else "Sistema operando em equilíbrio dentro das margens históricas."

    return {
        "today": today_str,
        "yesterday": yesterday_str,
        "last_registered_date": last_registered_date,
        "total_days": len(sorted_dates),
        "stats": stats_by_prop,
        "anomalies": anomalies,
        "lag1_correlations": lag1_correlations[:12],
        "today_predictions": today_predictions[:6],
        "executive_insight": executive_insight
    }


# -----------------------------------------------------------------------------
# Motor de Tendências (3-7d) & Matriz de Pesos Causais (T0 + Lag-1)
# -----------------------------------------------------------------------------
def detect_active_trends(data_by_date: dict, sorted_dates: list, max_gap_days: int = 2) -> list:
    """Detecta séries com 3 a 7 dias consecutivos de subida ou queda monótona."""
    today_d = datetime.date.today()
    skip_props = {"env_daylight_h", "env_temp_min", "env_temp_max", "env_humidity_avg", "env_pressure_delta"}
    trends = []

    for prop, meta in DAILY_PROPERTIES.items():
        if prop in skip_props:
            continue
        recs = [(d, data_by_date[d][prop]) for d in sorted_dates if prop in data_by_date[d]]
        if len(recs) < 3:
            continue
        last_d_str, _ = recs[-1]
        try:
            gap = (today_d - datetime.date.fromisoformat(last_d_str)).days
        except ValueError:
            continue
        if gap > max_gap_days:
            continue

        tail = recs[-7:]
        vals = [v for _, v in tail]
        # Garante que os dois últimos registros também respeitam o intervalo máximo de dias
        try:
            d_last = datetime.date.fromisoformat(tail[-1][0])
            d_prev = datetime.date.fromisoformat(tail[-2][0])
            if (d_last - d_prev).days > max_gap_days:
                continue
        except ValueError:
            continue
        # Checa sequência estritamente crescente ou decrescente terminando no último ponto
        direction = None
        if vals[-1] > vals[-2]:
            direction = "up"
        elif vals[-1] < vals[-2]:
            direction = "down"
        else:
            continue

        run = [vals[-1], vals[-2]]
        for idx in range(len(vals) - 3, -1, -1):
            cur, nxt = vals[idx], vals[idx + 1]
            # Verifica também se as datas são próximas (máx. 2 dias entre registros)
            d_cur = datetime.date.fromisoformat(tail[idx][0])
            d_nxt = datetime.date.fromisoformat(tail[idx + 1][0])
            if (d_nxt - d_cur).days > 2:
                break
            if direction == "up" and nxt > cur:
                run.append(cur)
            elif direction == "down" and nxt < cur:
                run.append(cur)
            else:
                break

        if len(run) >= 3:
            seq = [round(x, 2) for x in reversed(run)]
            pol = meta.get("polarity", "neutral")
            if (pol == "positive" and direction == "down") or (pol == "negative" and direction == "up"):
                status = "alerta"
            elif (pol == "positive" and direction == "up") or (pol == "negative" and direction == "down"):
                status = "destaque"
            else:
                status = "neutro"
            trends.append({
                "p": prop,
                "lbl": meta["label"],
                "dir": direction,
                "d": len(seq),
                "seq": seq,
                "delta_pct": round(((seq[-1] - seq[0]) / seq[0]) * 100.0, 1) if seq[0] != 0 else None,
                "st": status,
            })

    trends.sort(key=lambda t: (1 if t["st"] == "alerta" else 0, t["d"]), reverse=True)
    return trends[:4]


def compute_causal_drivers(data_by_date: dict, sorted_dates: list) -> dict:
    """
    Calcula pesos causais de Pearson (|r| >= 0.35, n >= 8) no Mesmo Dia (T0) e Dia Seguinte (Lag-1)
    para os 3 alvos centrais: exec_deep_work_h, cog_day_rating e cog_craving.
    """
    targets = ["exec_deep_work_h", "cog_day_rating", "cog_craving"]
    ignore_preds = {"env_daylight_h"}
    date_objs = {}
    for d in sorted_dates:
        try:
            date_objs[d] = datetime.date.fromisoformat(d)
        except ValueError:
            pass

    drivers_out = {}
    for py in targets:
        best_by_pred = {}
        for px, meta_x in DAILY_PROPERTIES.items():
            if px == py or px in ignore_preds:
                continue

            # 1. Mesmo Dia (T0 <-> T0)
            x_t0, y_t0 = [], []
            for d in sorted_dates:
                vx = data_by_date[d].get(px)
                vy = data_by_date[d].get(py)
                if vx is not None and vy is not None:
                    x_t0.append(vx)
                    y_t0.append(vy)

            # 2. Lag-1 (T-1 -> T0) estritamente em dias calendário consecutivos
            x_t1, y_t1 = [], []
            for i in range(1, len(sorted_dates)):
                d_prev, d_curr = sorted_dates[i - 1], sorted_dates[i]
                if d_prev in date_objs and d_curr in date_objs and (date_objs[d_curr] - date_objs[d_prev]).days == 1:
                    vx = data_by_date[d_prev].get(px)
                    vy = data_by_date[d_curr].get(py)
                    if vx is not None and vy is not None:
                        x_t1.append(vx)
                        y_t1.append(vy)

            for lag_tag, xs, ys in (("T0", x_t0, y_t0), ("T-1", x_t1, y_t1)):
                if len(xs) >= 8 and np.std(xs) > 0.001 and np.std(ys) > 0.001:
                    r = float(np.corrcoef(xs, ys)[0, 1])
                    if not math.isnan(r) and abs(r) >= 0.35:
                        prev_best = best_by_pred.get(px)
                        if prev_best is None or abs(r) > abs(prev_best["r"]):
                            best_by_pred[px] = {
                                "p": px,
                                "lag": lag_tag,
                                "r": round(r, 2),
                                "n": len(xs),
                            }

        all_cands = list(best_by_pred.values())
        positives = sorted([c for c in all_cands if c["r"] >= 0.35], key=lambda c: c["r"], reverse=True)[:3]
        negatives = sorted([c for c in all_cands if c["r"] <= -0.35], key=lambda c: c["r"])[:3]
        drivers_out[py] = {"pos": positives, "neg": negatives}

    return drivers_out


def load_recent_qualitative_meta(days_back: int = 90) -> dict:
    """
    Lê rapidamente metadados qualitativos (day_type, tags de bh_temperance_breach e cog_stress_source)
    das Dailies dos últimos `days_back` dias para contextualização causal retroativa (72h).
    """
    journal_path = Path(JOURNAL_DIR)
    if not journal_path.exists():
        return {}
    today_d = datetime.date.today()
    cutoff = today_d - datetime.timedelta(days=days_back)
    meta_by_date = {}

    def _parse_tag_list(raw_val) -> list:
        if not raw_val:
            return []
        s = str(raw_val).strip()
        if s in ("", "[]", "null", "~"):
            return []
        inner = s.strip("[]").strip()
        if not inner:
            return []
        return [x.strip().strip('"').strip("'").lower() for x in inner.split(",") if x.strip()]

    for f in journal_path.rglob("*.md"):
        m_dmy = re.match(r"^(\d{2})-(\d{2})-(\d{4})$", f.stem)
        m_ymd = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", f.stem)
        if m_dmy:
            iso = f"{m_dmy.group(3)}-{m_dmy.group(2)}-{m_dmy.group(1)}"
        elif m_ymd:
            iso = f.stem
        else:
            continue
        try:
            d_obj = datetime.date.fromisoformat(iso)
        except ValueError:
            continue
        if d_obj < cutoff or d_obj > today_d + datetime.timedelta(days=1):
            continue
        raw_props = extract_frontmatter(f)
        if not raw_props:
            continue
        meta_by_date[iso] = {
            "day_type": str(raw_props.get("day_type") or "").strip().lower(),
            "breaches": _parse_tag_list(raw_props.get("bh_temperance_breach")),
            "stress": _parse_tag_list(raw_props.get("cog_stress_source")),
        }
    return meta_by_date


def compute_context_72h(data_by_date: dict, sorted_dates: list, qual_meta: dict = None) -> dict:
    """
    Motor Causal Retroativo (Janela 72h: T-3..T-1 -> T0):
    Separa Contadores Duplos (Consistência de Hábito vs. Desvios de Dopamina Barata),
    detecta janela ativa de vale dopaminérgico de 48-72h pós-hiperestímulo,
    picos de estresse recentes, dias off e dívida de sono.
    """
    if not sorted_dates:
        return {}
    if qual_meta is None:
        qual_meta = load_recent_qualitative_meta(days_back=90)

    today_str = datetime.date.today().isoformat()
    as_of_str = today_str if today_str in data_by_date else sorted_dates[-1]
    as_of_d = datetime.date.fromisoformat(as_of_str)

    visual_tags = {"doomscrolling", "binge_media", "distraction_loop", "social_feed_spiral"}
    all_dates_desc = sorted(set(list(data_by_date.keys()) + list(qual_meta.keys())), reverse=True)

    last_full_relapse = None
    last_visual_breach = None
    last_visual_tags = []
    last_severe_trough_trigger = None

    for d_str in all_dates_desc:
        try:
            d_obj = datetime.date.fromisoformat(d_str)
        except ValueError:
            continue
        if d_obj > as_of_d:
            continue
        qm = qual_meta.get(d_str, {})
        breaches = qm.get("breaches", [])
        day_nums = data_by_date.get(d_str, {})
        temp_v = day_nums.get("cog_temperance")
        crav_v = day_nums.get("cog_craving")

        if last_full_relapse is None and "full_relapse" in breaches:
            last_full_relapse = d_str
        hit_vis = [t for t in breaches if t in visual_tags]
        if last_visual_breach is None and hit_vis:
            last_visual_breach = d_str
            last_visual_tags = hit_vis
        # Trigger de vale tônico nos dias anteriores (T-3..T-1): breach visual OU colapso severo (temp<=2 ou crav>=4)
        if last_severe_trough_trigger is None and d_obj < as_of_d:
            if hit_vis or (temp_v is not None and temp_v <= 2.0) or (crav_v is not None and crav_v >= 4.0):
                last_severe_trough_trigger = d_str

    days_since_full = (as_of_d - datetime.date.fromisoformat(last_full_relapse)).days if last_full_relapse else None
    days_since_visual = (as_of_d - datetime.date.fromisoformat(last_visual_breach)).days if last_visual_breach else None
    days_since_trigger = (as_of_d - datetime.date.fromisoformat(last_severe_trough_trigger)).days if last_severe_trough_trigger else None

    trough_active = days_since_trigger is not None and 1 <= days_since_trigger <= 3
    trough_until = (
        (datetime.date.fromisoformat(last_severe_trough_trigger) + datetime.timedelta(days=3)).isoformat()
        if trough_active else None
    )

    # Janela retroativa de 72h (T-3..T0 para estresse/sono; T-3..T-1 para dias off)
    family_shocks = []
    off_days = []
    sleep_vals = []
    for delta_d in (3, 2, 1, 0):
        d_iso = (as_of_d - datetime.timedelta(days=delta_d)).isoformat()
        qm = qual_meta.get(d_iso, {})
        if "family" in qm.get("stress", []):
            family_shocks.append(d_iso)
        if delta_d > 0 and qm.get("day_type", "").startswith("off"):
            off_days.append(d_iso)
        if delta_d <= 2:
            sh = data_by_date.get(d_iso, {}).get("bio_sleep_hours")
            if sh is not None:
                sleep_vals.append(sh)

    short_sleep = sum(1 for s in sleep_vals if s < 7.0)
    sleep_avg_72h = round(sum(sleep_vals) / len(sleep_vals), 2) if sleep_vals else None

    lenses = []
    if trough_active:
        lenses.append("post_overstimulation_trough_48_72h")
    if family_shocks:
        lenses.append("recent_family_shock_72h")
    if short_sleep >= 1 and (sleep_avg_72h or 8.0) < 7.2:
        lenses.append("sleep_debt_72h")
    if off_days:
        lenses.append("post_off_days_gap")

    return {
        "as_of": as_of_str,
        "habit_consistency_streak_days": days_since_full,
        "last_full_relapse_date": last_full_relapse,
        "visual_clean_days": days_since_visual,
        "last_visual_breach_date": last_visual_breach,
        "last_visual_breach_tags": last_visual_tags,
        "dopamine_trough_72h_active": trough_active,
        "dopamine_trough_trigger_date": last_severe_trough_trigger if trough_active else None,
        "dopamine_trough_until": trough_until,
        "family_shocks_72h": family_shocks,
        "off_days_72h": off_days,
        "sleep_avg_72h": sleep_avg_72h,
        "short_sleep_nights_72h": short_sleep,
        "verdict_lenses": lenses,
    }


def compute_key_deltas(base_res: dict, data_by_date: dict, sorted_dates: list) -> dict:
    """
    Calcula deterministicamente delta_vs_prev_pct (vs. registro anterior, com prev_date e gap_days)
    e delta_vs_avg_pct (vs. média 30d) para as 5 métricas-chave.
    """
    key_props = [
        "exec_deep_work_h",
        "exec_screen_time_h",
        "bio_sleep_hours",
        "bh_cheap_dopamine",
        "cog_craving",
    ]
    stats = base_res.get("stats", {})
    deltas = {}
    for p in key_props:
        recs = [(d, data_by_date[d][p]) for d in sorted_dates if p in data_by_date[d]]
        if not recs:
            continue
        cur_d, cur_v = recs[-1]
        prev_d, prev_v = (recs[-2][0], recs[-2][1]) if len(recs) >= 2 else (None, None)
        gap_days = None
        if prev_d is not None:
            try:
                gap_days = (datetime.date.fromisoformat(cur_d) - datetime.date.fromisoformat(prev_d)).days
            except ValueError:
                gap_days = None
        avg_30 = stats.get(p, {}).get("avg_30d")

        d_prev = round(((cur_v - prev_v) / prev_v) * 100.0, 1) if (prev_v is not None and prev_v != 0) else None
        d_avg = round(((cur_v - avg_30) / avg_30) * 100.0, 1) if (avg_30 is not None and avg_30 != 0) else None
        deltas[p] = {
            "val": round(cur_v, 2),
            "prev": round(prev_v, 2) if prev_v is not None else None,
            "prev_date": prev_d,
            "gap_days": gap_days,
            "avg_30d": round(avg_30, 2) if avg_30 is not None else None,
            "delta_vs_prev_pct": d_prev,
            "delta_vs_avg_pct": d_avg,
        }
    return deltas


def build_insights_payload(base_res: dict, data_by_date: dict, sorted_dates: list) -> dict:
    """Retorna bloco compacto de contexto retroativo 72h, tendências, deltas %, desvios Z-score e drivers causais."""
    trends = detect_active_trends(data_by_date, sorted_dates)
    drivers = compute_causal_drivers(data_by_date, sorted_dates)
    key_deltas = compute_key_deltas(base_res, data_by_date, sorted_dates)
    context_72h = compute_context_72h(data_by_date, sorted_dates)

    anoms_raw = [a for a in (base_res.get("anomalies") or []) if abs(float(a.get("z_score", 0))) >= 1.5]
    anoms_raw.sort(
        key=lambda a: (0 if str(a.get("prop", "")).startswith("env_") else 1, 1 if a.get("severity") == "alerta" else 0, abs(float(a.get("z_score", 0)))),
        reverse=True,
    )
    anoms_compact = [
        {
            "p": a["prop"],
            "lbl": a["label"],
            "val": a["value"],
            "avg": a["avg_30d"],
            "z": a["z_score"],
            "sev": a["severity"],
        }
        for a in anoms_raw[:4]
    ]

    return {
        "days": base_res["total_days"],
        "as_of": base_res["last_registered_date"],
        "context_72h": context_72h,
        "key_deltas": key_deltas,
        "active_trends": trends,
        "current_anomalies": anoms_compact,
        "top_drivers": drivers,
    }


def project_48h(base_res: dict, data_by_date: dict, sorted_dates: list) -> dict:
    """
    Projetor Preditivo 24h-48h (Lag-1 e Lag-2, samples >= 8, |r| >= 0.35):
    Lê os valores de HOJE (T0) e ONTEM (T-1) e projeta riscos e alavancas para Amanhã (T+1)
    e Depois de Amanhã (T+2) nos 6 alvos críticos.
    """
    critical_targets = [
        "cog_craving",
        "bh_temperance_breach",
        "exec_deep_work_h",
        "cog_day_rating",
        "cog_energy",
        "cog_mood",
    ]
    # Filtro de Senso Comum Causal: apenas alavancas acionáveis (sono, treino, tela, dopamina, fissura, foco)
    actionable_levers = {
        "bio_sleep_hours",
        "bio_sleep_quality",
        "bio_sleep_interruptions",
        "bio_training_load",
        "exec_deep_work_h",
        "exec_screen_time_h",
        "exec_procrastination",
        "exec_fragmentation",
        "bh_cheap_dopamine",
        "bh_shiny_object",
        "bh_temperance_breach",
        "cog_temperance",
        "cog_craving",
        "cog_rumination",
        "cog_anxiety",
        "cog_energy",
        "cog_mood",
        "cog_drive",
        "h_wind_down",
        "h_sunlight_am",
        "h_clean_diet",
        "h_water_goal",
    }
    date_objs = {}
    for d in sorted_dates:
        try:
            date_objs[d] = datetime.date.fromisoformat(d)
        except ValueError:
            pass

    # Calcula matriz Lag-1 (delta=1d) e Lag-2 (delta=2d) para os 6 alvos críticos
    lag_models = {1: [], 2: []}
    for lag_days in (1, 2):
        for py in critical_targets:
            for px, meta_x in DAILY_PROPERTIES.items():
                if px == py or px not in actionable_levers:
                    continue
                xs, ys = [], []
                for i in range(lag_days, len(sorted_dates)):
                    d_curr = sorted_dates[i]
                    if d_curr not in date_objs:
                        continue
                    target_prev_d = (date_objs[d_curr] - datetime.timedelta(days=lag_days)).isoformat()
                    if target_prev_d not in data_by_date:
                        continue
                    vx = data_by_date[target_prev_d].get(px)
                    vy = data_by_date[d_curr].get(py)
                    if vx is not None and vy is not None:
                        xs.append(vx)
                        ys.append(vy)
                if len(xs) >= 8 and np.std(xs) > 0.001 and np.std(ys) > 0.001:
                    r = float(np.corrcoef(xs, ys)[0, 1])
                    if not math.isnan(r) and abs(r) >= 0.35:
                        lag_models[lag_days].append({
                            "px": px,
                            "lx": meta_x["label"],
                            "py": py,
                            "ly": DAILY_PROPERTIES[py]["label"],
                            "r": round(r, 2),
                            "n": len(xs),
                            "lag": lag_days,
                        })

    today_str = datetime.date.today().isoformat()
    yesterday_str = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    t0_data = data_by_date.get(today_str, {})
    t1_data = data_by_date.get(yesterday_str, {})
    stats = base_res.get("stats", {})

    def _is_triggered(px: str, val: float) -> bool:
        if px == "bh_cheap_dopamine" and val >= 3.0:
            return True
        if px == "exec_screen_time_h" and (val >= 4.5 or val <= 2.5):
            return True
        if px == "bio_training_load" and (val == 0.0 or val >= 3.0):
            return True
        if px in ("cog_craving", "exec_procrastination", "cog_rumination") and val >= 3.0:
            return True
        if px == "exec_deep_work_h" and (val >= 6.0 or val <= 3.0):
            return True
        st = stats.get(px, {})
        avg_x = st.get("avg_30d")
        std_x = st.get("std", 0.0)
        if avg_x is None:
            return False
        return abs(val - avg_x) >= max(0.5 * std_x, 0.5)

    def _eval_horizon(source_data: dict, source_tag: str, lag_days: int) -> list:
        items = []
        seen_pairs = set()
        models = sorted(lag_models[lag_days], key=lambda m: abs(m["r"]), reverse=True)
        for m in models:
            px, py = m["px"], m["py"]
            if (px, py) in seen_pairs:
                continue
            val = source_data.get(px)
            if val is None or not _is_triggered(px, val):
                continue
            st = stats.get(px, {})
            avg_x = st.get("avg_30d", val)
            delta = val - avg_x
            if abs(delta) < 0.01:
                continue
            seen_pairs.add((px, py))
            effect_dir = "aumento" if (delta * m["r"] > 0) else "queda"
            pol_y = DAILY_PROPERTIES[py].get("polarity", "neutral")
            is_risk = (pol_y == "negative" and effect_dir == "aumento") or (pol_y == "positive" and effect_dir == "queda")
            abs_r = abs(m["r"])
            strength = "muito_forte" if abs_r >= 0.70 else ("moderada" if abs_r >= 0.45 else "leve")
            items.append({
                "src": px,
                "src_lbl": m["lx"],
                "src_val": round(val, 2),
                "avg": round(avg_x, 2),
                "from": source_tag,
                "lag": f"Lag-{lag_days}",
                "tgt": py,
                "tgt_lbl": m["ly"],
                "dir": effect_dir,
                "risk": is_risk,
                "strength": strength,
                "r": m["r"],
                "n": m["n"],
            })
        items.sort(key=lambda x: (1 if x["risk"] else 0, abs(x["r"])), reverse=True)
        return items

    # T+1: T0 via Lag-1 + T-1 via Lag-2
    t_plus_1 = _eval_horizon(t0_data, "hoje", 1) + _eval_horizon(t1_data, "ontem", 2)
    t_plus_1.sort(key=lambda x: (1 if x["risk"] else 0, abs(x["r"])), reverse=True)
    # Deduplica por (src, tgt) em T+1
    dedup_t1 = []
    seen_t1 = set()
    for it in t_plus_1:
        if (it["src"], it["tgt"]) not in seen_t1:
            seen_t1.add((it["src"], it["tgt"]))
            dedup_t1.append(it)

    # T+2: T0 via Lag-2
    t_plus_2 = _eval_horizon(t0_data, "hoje", 2)

    # Flags compostas determinísticas (streak sem treino, dopamina alta, tela alta)
    no_train_streak = 0
    for d in reversed(sorted_dates):
        tr = data_by_date[d].get("bio_training_load")
        if tr is None:
            continue
        if tr == 0.0:
            no_train_streak += 1
        else:
            break

    ctx72 = compute_context_72h(data_by_date, sorted_dates)
    compound_flags = {
        "no_training_streak_days": no_train_streak,
        "high_dopamine_today": (t0_data.get("bh_cheap_dopamine") or 0.0) >= 3.0,
        "high_screen_today": (t0_data.get("exec_screen_time_h") or 0.0) >= 5.0,
        "craving_elevated_today": (t0_data.get("cog_craving") or 0.0) >= 3.0,
        "in_dopamine_trough_72h": bool(ctx72.get("dopamine_trough_72h_active", False)),
    }

    lag2_top = sorted(lag_models[2], key=lambda m: abs(m["r"]), reverse=True)[:4]
    lag2_summary = [
        {"src": m["px"], "tgt": m["py"], "r": m["r"], "n": m["n"]}
        for m in lag2_top
    ]

    return {
        "as_of": today_str,
        "compound_flags": compound_flags,
        "t_plus_1": dedup_t1[:5],
        "t_plus_2": t_plus_2[:4],
        "lag2_top_links": lag2_summary,
    }


# -----------------------------------------------------------------------------
# Formatador do Relatório de Terminal (CLI)
# -----------------------------------------------------------------------------
class TermColor:
    CYAN = "\033[36m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    MAGENTA = "\033[35m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RESET = "\033[0m"


def print_cli_report(res: dict, detailed: bool = False):
    c = TermColor
    print()
    print(f"{c.CYAN}{c.BOLD}======================================================================{c.RESET}")
    print(f"{c.CYAN}{c.BOLD} TYLER // TELEMETRIA & PREDIÇÕES DA DAILY (v5.0){c.RESET}")
    print(f"{c.DIM} Base: {res['total_days']} Dailies registradas | Último log: {res['last_registered_date']}{c.RESET}")
    print(f"{c.CYAN}======================================================================{c.RESET}")
    print()

    # 1. Parecer do Tyler
    print(f"{c.BOLD}[ PARECER TÁTICO DO TYLER ]{c.RESET}")
    print(f"{c.GREEN}{res['executive_insight']}{c.RESET}")
    print()

    # 2. Predições para o Dia (Causa & Efeito Ontem -> Hoje)
    if res.get("today_predictions"):
        print(f"{c.BOLD}[ PREDIÇÕES TÁTICAS PARA HOJE (Impacto de Ontem) ]{c.RESET}")
        for pred in res["today_predictions"]:
            badge = f"{c.GREEN}[PROMISSOR]{c.RESET}" if pred["is_favorable"] else f"{c.YELLOW}[ATENÇÃO]{c.RESET}"
            print(f" • {badge} {pred['cause']}")
            print(f"   {c.DIM}└──>{c.RESET} {pred['effect']} (r = {pred['correlation_r']:+.2f})")
        print()

    # 3. Anomalias do Último Registro (Z-Score)
    if res.get("anomalies"):
        print(f"{c.BOLD}[ ANOMALIAS E DESVIOS SIGNIFICATIVOS (|Z| >= 1.5) ]{c.RESET}")
        for an in res["anomalies"]:
            badge = f"{c.RED}[CRÍTICO]{c.RESET}" if an["severity"] == "alerta" else f"{c.CYAN}[DESTAQUE]{c.RESET}"
            print(f" • {badge} {an['label']}: {c.BOLD}{an['value']}{an['unit']}{c.RESET} (Média: {an['avg_30d']}{an['unit']} | Z: {an['z_score']:+.1f})")
        print()

    # 4. Tabela de Métricas Vitais (v5.0)
    print(f"{c.BOLD}[ SNAPSHOT DE TELEMETRIA DAS DAILIES (v5.0) ]{c.RESET}")
    print(f"{c.DIM}{'Métrica':<28} {'Ontem':<8} {'Hoje':<8} {'Média 7d':<10} {'Média 30d':<10} {'Status'}{c.RESET}")
    print(f"{c.DIM}{'-'*72}{c.RESET}")

    key_metrics = [
        "bio_sleep_hours", "bio_sleep_quality", "bio_training_load",
        "exec_deep_work_h", "exec_screen_time_h", "exec_flow_state", "exec_leverage",
        "cog_day_rating", "cog_energy", "cog_clarity", "cog_mood", "cog_craving",
        "bh_cheap_dopamine"
    ]

    for km in key_metrics:
        s = res["stats"].get(km)
        if not s:
            continue
        v_yest = f"{s['val_yesterday']}{s['unit']}" if s['val_yesterday'] is not None else "-"
        v_today = f"{s['val_today']}{s['unit']}" if s['val_today'] is not None else "-"
        avg_7 = f"{s['avg_7d']}{s['unit']}"
        avg_30 = f"{s['avg_30d']}{s['unit']}"
        
        pol = s["polarity"]
        val_ref = s['val_today'] if s['val_today'] is not None else s['val_yesterday']
        status_sym = f"{c.GREEN}● No Alvo{c.RESET}"
        if val_ref is not None:
            if pol == "positive" and val_ref < s["avg_30d"]:
                status_sym = f"{c.YELLOW}▼ Abaixo{c.RESET}"
            elif pol == "negative" and val_ref > s["avg_30d"]:
                status_sym = f"{c.RED}▲ Elevado{c.RESET}"
            elif pol == "positive" and val_ref >= s["avg_30d"]:
                status_sym = f"{c.GREEN}▲ Acima{c.RESET}"

        print(f"{s['label']:<28} {v_yest:<8} {v_today:<8} {avg_7:<10} {avg_30:<10} {status_sym}")

    print()

    # 5. Top Forças de Causa e Efeito (Lag 1 Histórico)
    if res.get("lag1_correlations"):
        print(f"{c.BOLD}[ TOP RELAÇÕES DE CAUSA E EFEITO (Lag 1: Ontem -> Hoje) ]{c.RESET}")
        for corr in res["lag1_correlations"][:5]:
            sign = "+" if corr["r"] > 0 else "-"
            print(f" • [{sign}{abs(corr['r']):.2f}] {corr['insight']}")
        print()

    print(f"{c.CYAN}======================================================================{c.RESET}")
    print()


# -----------------------------------------------------------------------------
# Ponto de Entrada (CLI)
# -----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Tyler Daily Telemetry & Predictive Insights (v5.3.1)")
    parser.add_argument("--json", action="store_true", help="Retorna saída estruturada em JSON")
    parser.add_argument("--insights-json", action="store_true", help="Retorna bloco compacto (<2KB) de tendências, anomalias e drivers T0/Lag-1")
    parser.add_argument("--project-48h", action="store_true", help="Projeta impactos 24h-48h (Lag-1 e Lag-2) a partir dos dados de hoje")
    parser.add_argument("--simulate-json", type=str, default=None, help="JSON com overrides em memória para dry-run de hoje sem gravar no disco")
    parser.add_argument("--predict", action="store_true", help="Foca nas predições e causa/efeito de hoje")
    parser.add_argument("--summary", action="store_true", help="Retorna apenas o parecer executivo em texto")

    args = parser.parse_args()

    data_by_date, sorted_dates = load_all_dailies()
    if args.simulate_json:
        try:
            sim_dict = json.loads(args.simulate_json)
        except Exception as exc:
            print(json.dumps({"error": f"simulate-json inválido: {exc}"}))
            sys.exit(1)
        today_iso = datetime.date.today().isoformat()
        if today_iso not in data_by_date:
            data_by_date[today_iso] = {}
        for k, raw_v in sim_dict.items():
            target_key = LEGACY_BRIDGE.get(k, k)
            if target_key in DAILY_PROPERTIES:
                v_num = parse_scalar(raw_v, key=target_key)
                if v_num is not None:
                    data_by_date[today_iso][target_key] = v_num
        sorted_dates = sorted(data_by_date.keys())

    if args.insights_json:
        if not sorted_dates:
            print(json.dumps({"error": "Nenhuma daily note encontrada."}))
            sys.exit(1)
        res = analyze_telemetry(data_by_date, sorted_dates)
        insights = build_insights_payload(res, data_by_date, sorted_dates)
        print(json.dumps(insights, ensure_ascii=False, separators=(",", ":")))
        return

    if args.project_48h:
        if not sorted_dates:
            print(json.dumps({"error": "Nenhuma daily note encontrada."}))
            sys.exit(1)
        res = analyze_telemetry(data_by_date, sorted_dates)
        proj = project_48h(res, data_by_date, sorted_dates)
        if args.json:
            print(json.dumps(proj, ensure_ascii=False, separators=(",", ":")))
        else:
            print(json.dumps(proj, ensure_ascii=False, indent=2))
        return

    res = analyze_telemetry(data_by_date, sorted_dates)
    if "error" in res:
        print(f"Erro: {res['error']}", file=sys.stderr)
        sys.exit(1)

    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    if args.summary:
        print(res["executive_insight"])
        return

    if args.predict:
        c = TermColor
        print(f"\n{c.BOLD}[ PREDIÇÕES TÁTICAS PARA HOJE (Ontem -> Hoje) ]{c.RESET}")
        print(f"{c.GREEN}{res['executive_insight']}{c.RESET}\n")
        for pred in res.get("today_predictions", []):
            badge = f"{c.GREEN}[PROMISSOR]{c.RESET}" if pred["is_favorable"] else f"{c.YELLOW}[ATENÇÃO]{c.RESET}"
            print(f" • {badge} {pred['cause']}")
            print(f"   {c.DIM}└──>{c.RESET} {pred['effect']} (r = {pred['correlation_r']:+.2f})")
        print()
        return

    print_cli_report(res)


if __name__ == "__main__":
    main()
