"""
core/integrations.py — Clima Open-Meteo (Local), Anki SQLite, Git PoW & Daily Engine
=============================================================================================
Integrações nativas e determinísticas do T.Y.L.E.R MARK II (Kernel v5.0):
- sync_weather(): Consulta Open-Meteo para Local (ontem + hoje), calcula
  env_weather (WMO), env_temp_min, env_temp_max, env_humidity_avg, env_pressure_delta,
  env_daylight_h e env_aqi_pollen, grava em weather_log (SQLite) e injeta na Daily.
- check_anki_status(): Copia o banco do Anki para /tmp/anki_ro.sqlite (ou usa anki-cli)
  e retorna revisões feitas hoje e cards pendentes por deck.
- Funções de gerenciamento cirúrgico da Daily Note (ensure_daily_note, apply_daily_set_args,
  audit_daily_empty_fields) e leitura do Ciclo Ativo (Cycle 5.md).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import urllib.request
import yaml

from .config import (
    ANKI_DB_PATH,
    AUTO_SENSOR_FIELDS,
    CENTRAL_DIR,
    CLASS_FOLDER_MAP,
    CODE_WORKSPACE_DIR,
    DEFAULT_LAT,
    DEFAULT_LON,
    LOCAL_BIN_DIR,
    MANDATORY_DAILY_FIELDS,
    NARRATIVE_INFERABLE_FIELDS,
    SKILL_ROOT,
    STRICT_HUMAN_FIELDS,
    TEMPLATES_DIR,
    TIMEZONE_URL,
    get_daily_path,
    get_season_south,
)
from .db import get_day_events, get_events_range, record_weather_log
from .kinetic_bridge import extract_yaml_scalar, set_yaml_scalar, split_frontmatter_and_body


# ---------------------------------------------------------------------------
# 1. CLASSIFICAÇÃO BIOCLIMÁTICA CANÔNICA (JANELA DIURNA 07-18 + SUN_RATIO -> 5 ENUMS)
# ---------------------------------------------------------------------------
def determine_weather(
    wcode: int,
    p_sum: float,
    p_hours: float,
    sun_sec: float,
    day_sec: float,
    h_clouds_day: List[float],
    rain_hours: int = 0,
    overcast_hours: int = 0,
    fog_hours: int = 0,
    storm_hours: int = 0,
    daytime_hours: Optional[int] = None,
    daytime_p_sum: Optional[float] = None,
    sig_rain_hours: Optional[int] = None,
    wet_or_storm_hours: Optional[int] = None,
    early_sunny_open: bool = False,
    late_convective_only: bool = False,
) -> str:
    """
    Classificação meteorológica bioclimática pela predominância da janela diurna 07:00–18:00 (v5.3.5):
    Retorna estritamente um dos 5 valores canônicos de classDaily.md:
    sun | cloudy | rain | storm | fog

    Regras Bioclimáticas:
    1. Evita falsos positivos de pancadas isoladas de fim de tarde e código WMO 24h (`wcode`):
       só classifica como `rain` ou `storm` com precipitação significativa (`>= 0.5 mm/h`) ou
       código de tempestade (95, 96, 99) em >= 50% das horas diurnas (07:00–18:00), ou
       acumulado diurno >= 10.0 mm.
    2. Exceção convectiva vespertina: se manhã e início da tarde (07:00–15:59) tiveram sol aberto /
       alta radiação solar e o tempo fechou apenas após as 16:00 (< 50% das horas diurnas com chuva),
       mantém `sun` mesmo no shutdown à noite (registrando a pancada apenas no contexto do dia).
    3. `fog`: nevoeiro predominante (>= 50% das horas diurnas ou >= 3h com cobertura >= 80% e sun_ratio < 0.25).
    4. `sun` vs `cloudy`: `sun` por predominância solar/baixa nebulosidade na janela diurna.
    """
    sun_h = sun_sec / 3600.0 if sun_sec else 0.0
    day_h = day_sec / 3600.0 if day_sec else 13.0
    sun_ratio = (sun_h / day_h) if day_h > 0 else 0.0
    avg_cloud = (sum(h_clouds_day) / len(h_clouds_day)) if h_clouds_day else 50.0

    total_day_h = max(1, daytime_hours if daytime_hours is not None else (len(h_clouds_day) or 12))
    eff_p_sum = daytime_p_sum if daytime_p_sum is not None else p_sum
    eff_sig_rain = sig_rain_hours if sig_rain_hours is not None else rain_hours
    eff_wet_or_storm = (
        wet_or_storm_hours
        if wet_or_storm_hours is not None
        else max(eff_sig_rain, storm_hours)
    )

    storm_ratio = storm_hours / total_day_h
    wet_or_storm_ratio = eff_wet_or_storm / total_day_h
    overcast_ratio = overcast_hours / total_day_h
    fog_ratio = fog_hours / total_day_h

    # 1. PROTEÇÃO CONVECTIVA VESPERTINA: manhã/início da tarde de sol aberto + fechamento pós-16:00
    if early_sunny_open and late_convective_only and wet_or_storm_ratio < 0.50:
        return "sun"

    # 2. TEMPESTADE PREDOMINANTE (storm): >= 50% das horas diurnas com trovoada
    #    ou acumulado diurno >= 10 mm com múltiplos episódios elétricos diurnos
    if storm_ratio >= 0.50 or (eff_p_sum >= 10.0 and storm_hours >= 2) or (
        wet_or_storm_ratio >= 0.50 and storm_hours >= max(3, eff_sig_rain)
    ):
        return "storm"

    # 3. CHUVA PREDOMINANTE (rain): >= 50% das horas diurnas >= 0.5 mm/h ou acumulado diurno >= 10 mm
    if wet_or_storm_ratio >= 0.50 or eff_p_sum >= 10.0:
        return "rain"

    # 4. NEVOEIRO (fog)
    if fog_ratio >= 0.50 or (fog_hours >= 3 and avg_cloud >= 80.0 and sun_ratio < 0.25):
        return "fog"

    # 5. SOL DOMINANTE (sun): predominância diurna clara
    if (
        (avg_cloud < 60.0 and sun_ratio >= 0.45)
        or (sun_ratio >= 0.65 and avg_cloud < 72.0 and overcast_ratio < 0.50)
        or early_sunny_open
    ):
        return "sun"

    # 6. NUBLADO (cloudy)
    return "cloudy"


# ---------------------------------------------------------------------------
# 2. SYNC METEOROLÓGICO AUTOMÁTICO (OPEN-METEO LOCAL)
# ---------------------------------------------------------------------------
def sync_weather(dt: Optional[datetime] = None, inject_daily: bool = True, force: bool = False) -> Dict[str, Any]:
    """
    Consulta a API Open-Meteo para Local (buscando ontem + hoje via past_days=1),
    calcula os sensores meteorológicos bioclimáticos (sun | cloudy | rain | storm | fog) + AQI,
    grava em weather_log no SQLite e injeta diretamente nos campos env_* da Daily de hoje.
    """
    target_dt = dt or datetime.now()
    date_iso = target_dt.strftime("%Y-%m-%d")

    weather_url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={DEFAULT_LAT}&longitude={DEFAULT_LON}"
        f"&daily=weather_code,temperature_2m_max,temperature_2m_min,"
        f"precipitation_sum,precipitation_hours,sunshine_duration,"
        f"relative_humidity_2m_mean,surface_pressure_mean,daylight_duration"
        f"&hourly=cloud_cover,precipitation,is_day,weather_code,relative_humidity_2m,direct_radiation"
        f"&current=weather_code,temperature_2m,relative_humidity_2m,cloud_cover,precipitation,direct_radiation,is_day"
        f"&past_days=1&forecast_days=1"
        f"&timezone={TIMEZONE_URL}"
    )
    aq_url = (
        f"https://air-quality-api.open-meteo.com/v1/air-quality"
        f"?latitude={DEFAULT_LAT}&longitude={DEFAULT_LON}"
        f"&current=european_aqi&timezone={TIMEZONE_URL}"
    )
    metar_url = "https://aviationweather.gov/api/data/metar?ids=LOCAL_METAR&format=json"

    def _fetch_json(url: str, timeout: float) -> Any:
        req = urllib.request.Request(url, headers={"User-Agent": "TylerCore/5.2"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    w_data: Dict[str, Any] = {}
    aq_data: Dict[str, Any] = {}
    metar_obs: Optional[Dict[str, Any]] = None

    with ThreadPoolExecutor(max_workers=3) as pool:
        fw = pool.submit(_fetch_json, weather_url, 6.0)
        fa = pool.submit(_fetch_json, aq_url, 4.0)
        fm = pool.submit(_fetch_json, metar_url, 2.5)
        try:
            w_data = fw.result()
        except Exception as exc:
            return {"status": "error", "message": f"Falha ao consultar Open-Meteo: {exc}"}
        try:
            aq_data = fa.result()
        except Exception:
            aq_data = {}
        try:
            m_res = fm.result()
            if isinstance(m_res, list) and m_res:
                metar_obs = m_res[0]
        except Exception:
            metar_obs = None

    aqi_val: Optional[int] = None
    raw_aqi = aq_data.get("current", {}).get("european_aqi") if isinstance(aq_data, dict) else None
    if raw_aqi is not None:
        try:
            aqi_val = int(round(float(raw_aqi)))
        except Exception:
            pass

    daily = w_data.get("daily", {})
    hourly = w_data.get("hourly", {})
    dates = daily.get("time", [])
    today_idx = -1
    if date_iso in dates:
        today_idx = dates.index(date_iso)

    wcodes = daily.get("weather_code", [0])
    t_mins = daily.get("temperature_2m_min", [0.0])
    t_maxs = daily.get("temperature_2m_max", [0.0])
    humids = daily.get("relative_humidity_2m_mean", [0])
    pressures = daily.get("surface_pressure_mean", [0.0, 0.0])
    daylights = daily.get("daylight_duration", [48000.0])
    sunshines = daily.get("sunshine_duration", [0.0])
    p_sums = daily.get("precipitation_sum", [0.0])
    p_hours_list = daily.get("precipitation_hours", [0.0])

    wcode_today = int(wcodes[today_idx]) if wcodes else 0
    daylight_sec = float(daylights[today_idx]) if daylights else 48000.0
    sunshine_sec = float(sunshines[today_idx]) if sunshines else 0.0
    precip_sum = float(p_sums[today_idx]) if p_sums else 0.0
    precip_hours = float(p_hours_list[today_idx]) if p_hours_list else 0.0

    # Extrai métricas estritamente na janela diurna predominante (07:00 às 18:00) de hoje (date_iso)
    h_times = hourly.get("time", [])
    h_clouds = hourly.get("cloud_cover", [])
    h_precips = hourly.get("precipitation", [])
    h_wcodes = hourly.get("weather_code", [])
    h_humids = hourly.get("relative_humidity_2m", [])
    h_rads = hourly.get("direct_radiation", [])

    daylight_clouds: List[float] = []
    daytime_p_sum = 0.0
    rain_hours = 0
    sig_rain_hours = 0
    wet_or_storm_hours = 0
    overcast_hours = 0
    fog_hours = 0
    storm_hours = 0

    # Subjanelas: manhã/início da tarde (07:00–15:59) vs. fechamento vespertino (>= 16:00)
    early_clouds: List[float] = []
    early_rads: List[float] = []
    early_p_sum = 0.0
    early_sig_rain_hours = 0
    early_storm_hours = 0
    late_wet_or_storm_hours = 0
    convective_episodes: List[str] = []

    for i, t_str in enumerate(h_times):
        t_s = str(t_str)
        if not t_s.startswith(date_iso):
            continue
        hour_val = int(t_s[11:13]) if len(t_s) >= 13 else 12

        cld = float(h_clouds[i]) if i < len(h_clouds) and h_clouds[i] is not None else 50.0
        prc = float(h_precips[i]) if i < len(h_precips) and h_precips[i] is not None else 0.0
        wc = int(h_wcodes[i]) if i < len(h_wcodes) and h_wcodes[i] is not None else 0
        hum = float(h_humids[i]) if i < len(h_humids) and h_humids[i] is not None else 50.0
        rad = float(h_rads[i]) if i < len(h_rads) and h_rads[i] is not None else 0.0

        is_storm = wc in (95, 96, 99)
        is_sig_rain = prc >= 0.5

        if hour_val >= 16 and (is_sig_rain or is_storm):
            tag = "trovoada" if is_storm else "pancada"
            convective_episodes.append(f"{hour_val:02d}:00 ({tag} {prc:.1f}mm)")

        if not (7 <= hour_val <= 18):
            continue

        daylight_clouds.append(cld)
        daytime_p_sum += prc
        if cld >= 80.0:
            overcast_hours += 1
        if prc >= 0.1 or wc in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
            rain_hours += 1
        if is_sig_rain:
            sig_rain_hours += 1
        if is_storm:
            storm_hours += 1
        if is_sig_rain or is_storm:
            wet_or_storm_hours += 1
        if wc in (45, 48) and hum >= 85.0:
            fog_hours += 1

        if hour_val <= 15:
            early_clouds.append(cld)
            early_rads.append(rad)
            early_p_sum += prc
            if is_sig_rain:
                early_sig_rain_hours += 1
            if is_storm:
                early_storm_hours += 1
        else:
            if is_sig_rain or is_storm:
                late_wet_or_storm_hours += 1

    early_avg_cloud = (sum(early_clouds) / len(early_clouds)) if early_clouds else 50.0
    early_avg_rad = (sum(early_rads) / len(early_rads)) if early_rads else 0.0
    early_max_rad = max(early_rads) if early_rads else 0.0
    early_sunny_open = (
        len(early_clouds) >= 4
        and early_storm_hours == 0
        and early_sig_rain_hours <= 1
        and early_p_sum < 2.0
        and (
            early_avg_cloud < 60.0
            or (early_avg_rad >= 420.0 and early_max_rad >= 550.0 and early_avg_cloud < 68.0)
        )
    )
    late_convective_only = (
        late_wet_or_storm_hours >= 1
        and early_storm_hours == 0
        and early_sig_rain_hours <= 1
        and early_p_sum < 2.0
    )

    env_weather = determine_weather(
        wcode=wcode_today,
        p_sum=precip_sum,
        p_hours=precip_hours,
        sun_sec=sunshine_sec,
        day_sec=daylight_sec,
        h_clouds_day=daylight_clouds,
        rain_hours=rain_hours,
        overcast_hours=overcast_hours,
        fog_hours=fog_hours,
        storm_hours=storm_hours,
        daytime_hours=len(daylight_clouds) or 12,
        daytime_p_sum=round(daytime_p_sum, 2),
        sig_rain_hours=sig_rain_hours,
        wet_or_storm_hours=wet_or_storm_hours,
        early_sunny_open=early_sunny_open,
        late_convective_only=late_convective_only,
    )

    # Condição real AGORA (current_sky): prioriza estação METAR LOCAL_METAR (estação local) + radiação solar direta
    curr_data = w_data.get("current", {})
    curr_wc = int(curr_data.get("weather_code", 0)) if curr_data.get("weather_code") is not None else 0
    curr_cloud = float(curr_data.get("cloud_cover", 0.0)) if curr_data.get("cloud_cover") is not None else 0.0
    curr_precip = float(curr_data.get("precipitation", 0.0)) if curr_data.get("precipitation") is not None else 0.0
    curr_direct_rad = float(curr_data.get("direct_radiation", 0.0)) if curr_data.get("direct_radiation") is not None else 0.0
    curr_is_day = int(curr_data.get("is_day", 1)) if curr_data.get("is_day") is not None else 1

    current_sky: Optional[str] = None
    weather_source = "open_meteo"
    if isinstance(metar_obs, dict):
        obs_ts = metar_obs.get("obsTime")
        is_fresh = True
        if isinstance(obs_ts, (int, float)):
            age_s = datetime.now().timestamp() - float(obs_ts)
            is_fresh = age_s <= 10800  # até 3h
        if is_fresh:
            weather_source = "metar_local_metar+open_meteo"
            wx_str = str(metar_obs.get("wxString") or "").upper()
            cover = str(metar_obs.get("cover") or "").upper()
            if "TS" in wx_str:
                current_sky = "storm"
            elif any(tok in wx_str for tok in ("RA", "DZ", "SH")):
                current_sky = "rain"
            elif "FG" in wx_str:
                current_sky = "fog"
            elif cover in ("CLR", "CAVOK", "FEW", "SCT") or (curr_is_day == 1 and curr_direct_rad >= 300.0):
                current_sky = "sun"
            elif cover in ("BKN", "OVC"):
                current_sky = "sun" if (curr_is_day == 1 and curr_direct_rad >= 450.0) else "cloudy"

    if current_sky is None:
        if curr_precip == 0.0 and curr_cloud < 50.0:
            current_sky = "sun"
        elif curr_is_day == 1 and curr_direct_rad >= 350.0 and curr_precip <= 0.2:
            current_sky = "sun"
        elif curr_wc in (95, 96, 99) and curr_precip > 0.2:
            current_sky = "storm"
        elif curr_precip > 0.2 or (curr_wc in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82) and curr_direct_rad < 250.0):
            current_sky = "rain"
        elif curr_wc in (45, 48):
            current_sky = "fog"
        elif curr_cloud >= 50.0:
            current_sky = "cloudy"
        else:
            current_sky = "sun"

    # Previsão para mais tarde hoje (horas após a hora atual)
    cur_hour = target_dt.hour
    forecast_rain_hour: Optional[int] = None
    forecast_rain_p = 0.0
    for i, t_str in enumerate(h_times):
        t_s = str(t_str)
        if not t_s.startswith(date_iso):
            continue
        h_val = int(t_s[11:13]) if len(t_s) >= 13 else 0
        if h_val <= cur_hour:
            continue
        prc = float(h_precips[i]) if i < len(h_precips) and h_precips[i] is not None else 0.0
        wc = int(h_wcodes[i]) if i < len(h_wcodes) and h_wcodes[i] is not None else 0
        if prc >= 0.3 or (prc >= 0.1 and wc in (51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99)):
            if forecast_rain_hour is None:
                forecast_rain_hour = h_val
            if prc > forecast_rain_p:
                forecast_rain_p = prc

    if forecast_rain_hour is not None:
        forecast_later = f"Chuva prevista a partir das {forecast_rain_hour:02d}:00 (pico: {forecast_rain_p:.1f}mm)"
    else:
        forecast_later = "Sem previsão de chuva para as próximas horas hoje"

    # Regra Real-Time Sky: antes das 16h, a condição real observada governa env_weather;
    # às 16h mantém sol real se observado, e no fechamento (>= 17h) vale a predominância diurna (07-18h)
    # sem que pancada convectiva pós-16:00 derrube manhã/início da tarde de sol aberto.
    if cur_hour < 16 and current_sky in ("sun", "cloudy", "fog"):
        env_weather = current_sky
    elif cur_hour == 16 and current_sky == "sun":
        env_weather = "sun"

    env_temp_min = round(float(t_mins[today_idx]), 1) if t_mins else 0.0
    env_temp_max = round(float(t_maxs[today_idx]), 1) if t_maxs else 0.0
    env_humidity_avg = int(round(float(humids[today_idx]))) if humids else 0

    # Delta barométrico: pressão média de hoje menos pressão média de ontem
    if len(pressures) >= 2 and pressures[today_idx] is not None and pressures[today_idx - 1] is not None:
        env_pressure_delta = round(float(pressures[today_idx]) - float(pressures[today_idx - 1]), 1)
    else:
        env_pressure_delta = 0.0

    env_daylight_h = round(daylight_sec / 3600.0, 1)

    record_weather_log(
        date_str=date_iso,
        env_weather=env_weather,
        env_temp_min=env_temp_min,
        env_temp_max=env_temp_max,
        env_humidity_avg=env_humidity_avg,
        env_pressure_delta=env_pressure_delta,
        env_daylight_h=env_daylight_h,
        env_aqi_pollen=aqi_val,
    )

    telemetry: Dict[str, Any] = {
        "env_weather": env_weather,
        "current_sky": current_sky,
        "weather_source": weather_source,
        "forecast_later": forecast_later,
        "env_temp_min": env_temp_min,
        "env_temp_max": env_temp_max,
        "env_humidity_avg": env_humidity_avg,
        "env_pressure_delta": env_pressure_delta,
        "env_daylight_h": env_daylight_h,
    }
    if convective_episodes and env_weather in ("sun", "cloudy"):
        telemetry["convective_event"] = (
            f"Pancada/tempestade após 16:00 ({', '.join(convective_episodes[:3])}) "
            f"— env_weather={env_weather} preservado pela predominância diurna (registrar apenas no texto/contexto)"
        )
    if aqi_val is not None:
        telemetry["env_aqi_pollen"] = aqi_val

    daily_path = get_daily_path(target_dt)
    injected = False
    if inject_daily and daily_path.exists():
        injected = inject_env_into_daily(daily_path, telemetry, force=force)

    return {
        "status": "ok",
        "date": date_iso,
        "daily_injected": injected,
        "daily_path": str(daily_path),
        "telemetry": telemetry,
    }


def inject_env_into_daily(daily_path: Path, env_data: Dict[str, Any], force: bool = False) -> bool:
    """Injeta exclusivamente os campos canônicos env_* no frontmatter da Daily preservando os demais campos e overrides manuais."""
    if not daily_path.exists():
        return False
    st = os.stat(daily_path)
    text = daily_path.read_text(encoding="utf-8")
    fm, body = split_frontmatter_and_body(text)
    if not fm:
        return False

    # Filtra estritamente os campos canônicos que começam com 'env_' pertencentes ao schema de classDaily
    data_to_inject = {k: v for k, v in env_data.items() if k.startswith("env_")}

    # Proteção de override manual: se env_weather já existe e não for force, preserva
    existing_weather = extract_yaml_scalar(fm, "env_weather")
    if existing_weather and existing_weather.strip() and not force:
        data_to_inject.pop("env_weather", None)

    for k, v in data_to_inject.items():
        if v is not None:
            fm = set_yaml_scalar(fm, k, v)

    if not fm.endswith("\n"):
        fm += "\n"
    if not body.startswith("\n"):
        body = "\n\n" + body.lstrip("\n")
    daily_path.write_text(f"---\n{fm}---{body}", encoding="utf-8")
    os.utime(daily_path, ns=(st.st_atime_ns, st.st_mtime_ns))
    return True


# ---------------------------------------------------------------------------
# 3. INSPEÇÃO DIRETA DO ANKI (SQLITE /TMP + ANKI-CLI)
# ---------------------------------------------------------------------------
def check_anki_status() -> Dict[str, Any]:
    """
    Inspeciona o status do Anki copiando o banco SQLite local para /tmp/anki_ro.sqlite
    (à prova de locks caso o Anki Desktop esteja aberto) e complementando com anki-cli today.
    Retorna quantos cards foram revisados hoje e quantos estão pendentes por deck.
    """
    result: Dict[str, Any] = {
        "cards_reviewed_today": 0,
        "due_cards_total": 0,
        "decks": [],
        "reviewed_decks_today": {},
        "source": "none",
        "streak_alert": True,
    }

    if ANKI_DB_PATH.exists():
        tmp_db = Path("/tmp/anki_ro.sqlite")
        try:
            shutil.copy2(ANKI_DB_PATH, tmp_db)
            for ext in ("-wal", "-shm"):
                wal_src = Path(str(ANKI_DB_PATH) + ext)
                if wal_src.exists():
                    shutil.copy2(wal_src, Path(str(tmp_db) + ext))

            conn = sqlite3.connect(str(tmp_db))
            conn.create_collation("unicase", lambda a, b: (a.lower() > b.lower()) - (a.lower() < b.lower()))
            cur = conn.cursor()

            # 1. 04:00 AM Cutoff para contagem canônica de hoje e ontem no Anki
            now = datetime.now()
            if now.hour < 4:
                cutoff_today = (now - timedelta(days=1)).replace(hour=4, minute=0, second=0, microsecond=0)
            else:
                cutoff_today = now.replace(hour=4, minute=0, second=0, microsecond=0)
            cutoff_yesterday = cutoff_today - timedelta(days=1)
            today_ms = int(cutoff_today.timestamp() * 1000)
            yesterday_ms = int(cutoff_yesterday.timestamp() * 1000)

            cur.execute("SELECT COUNT(*) FROM revlog WHERE id >= ?", (today_ms,))
            rev_row = cur.fetchone()
            reviewed_today = int(rev_row[0]) if rev_row else 0

            cur.execute("SELECT COUNT(*) FROM revlog WHERE id >= ? AND id < ?", (yesterday_ms, today_ms))
            rev_yest_row = cur.fetchone()
            reviewed_yesterday = int(rev_yest_row[0]) if rev_yest_row else 0

            # 1.1 Decks revisados hoje com contagem individual
            reviewed_decks_today: Dict[str, int] = {}
            try:
                cur.execute(
                    """
                    SELECT d.name, COUNT(*)
                    FROM revlog r
                    JOIN cards c ON r.cid = c.id
                    JOIN decks d ON c.did = d.id
                    WHERE r.id >= ?
                    GROUP BY d.name
                    """,
                    (today_ms,),
                )
                for d_name, d_cnt in cur.fetchall():
                    clean_name = str(d_name).replace("\x1f", "::")
                    reviewed_decks_today[clean_name] = int(d_cnt)
            except Exception:
                pass

            # 2. Decks e contagem de cards (queue in (1,2,3) ou novos)
            cur.execute("SELECT id, name FROM decks")
            deck_map: Dict[int, str] = {}
            for d_id, d_name in cur.fetchall():
                deck_map[int(d_id)] = str(d_name).replace("\x1f", "::")

            cur.execute("SELECT did, queue, COUNT(*) FROM cards GROUP BY did, queue")
            deck_stats: Dict[int, Dict[str, int]] = {}
            for did, queue, cnt in cur.fetchall():
                st = deck_stats.setdefault(int(did), {"new": 0, "learning": 0, "review": 0, "total": 0})
                st["total"] += int(cnt)
                if int(queue) == 0:
                    st["new"] += int(cnt)
                elif int(queue) in (1, 3):
                    st["learning"] += int(cnt)
                elif int(queue) == 2:
                    st["review"] += int(cnt)

            conn.close()

            decks_list = []
            due_total = 0
            for did, dname in sorted(deck_map.items(), key=lambda x: x[1]):
                st = deck_stats.get(did, {"new": 0, "learning": 0, "review": 0, "total": 0})
                if st["total"] == 0 and dname == "Default":
                    continue
                due_total += st["learning"]
                decks_list.append(
                    {
                        "deck": dname,
                        "total": st["total"],
                        "new": st["new"],
                        "learning": st["learning"],
                        "review_pool": st["review"],
                    }
                )

            result["cards_reviewed_today"] = reviewed_today
            result["cards_reviewed_yesterday"] = reviewed_yesterday
            result["pending_due_queue_now"] = due_total
            result["due_cards_total"] = due_total
            result["decks"] = decks_list
            result["reviewed_decks_today"] = reviewed_decks_today
            result["source"] = "sqlite_ro_copy"
            result["streak_alert"] = reviewed_today == 0
            result["due_cards_total"] = due_total
            result["decks"] = decks_list
            result["reviewed_decks_today"] = reviewed_decks_today
            result["source"] = "sqlite_ro_copy"
            result["streak_alert"] = reviewed_today == 0
            return result
        except Exception:
            pass

    # Fallback via anki-cli today
    anki_bin = LOCAL_BIN_DIR / "anki-cli"
    if anki_bin.exists():
        try:
            proc = subprocess.run([str(anki_bin), "today"], capture_output=True, text=True, timeout=3)
            if proc.returncode == 0 and proc.stdout:
                data = json.loads(proc.stdout)
                cnt = int(data.get("cards_reviewed_today", 0))
                result["cards_reviewed_today"] = cnt
                result["source"] = data.get("mode", "anki-cli")
                result["streak_alert"] = cnt == 0
        except Exception:
            pass

    return result


# ---------------------------------------------------------------------------
# 4. GESTÃO DA DAILY NOTE, CICLO ATIVO E AUDITORIA DE SHUTDOWN
# ---------------------------------------------------------------------------
def ensure_daily_note(dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Garante que a Daily Note de hoje (DD-MM-YYYY.md) existe na Sprint correta.
    Se não existir, instancia a partir de Central/Configs/Templates/Daily.md.
    """
    target_dt = dt or datetime.now()
    daily_path = get_daily_path(target_dt)
    if daily_path.exists():
        return {"created": False, "path": str(daily_path)}

    daily_path.parent.mkdir(parents=True, exist_ok=True)
    tpl_path = TEMPLATES_DIR / "Daily.md"
    iso_year, iso_week, iso_weekday = target_dt.isocalendar()
    sprint_link = f'"[[sprint-{iso_week:02d}]]"'
    now_fmt = target_dt.strftime("%d-%m-%Y %H:%M")
    date_iso = target_dt.strftime("%Y-%m-%d")
    season = get_season_south(target_dt)

    if tpl_path.exists():
        raw = tpl_path.read_text(encoding="utf-8")
        # Substitui o bloco Templater de Parent
        raw = re.sub(r'Parent:\s*"<%\*[\s\S]*?%>"', f"Parent: {sprint_link}", raw)
        raw = re.sub(r"<%\s*'classDaily'\s*%>", "classDaily", raw)
        raw = re.sub(r"<%\s*tp\.date\.now\(['\"]YYYY-MM-DD['\"]\)\s*%>", date_iso, raw)
        raw = re.sub(r"<%\s*tp\.date\.now\(['\"]E['\"]\)\s*%>", str(iso_weekday), raw)
        raw = re.sub(r"<%\s*tp\.date\.now\(['\"]DD-MM-YYYY HH:mm['\"]\)\s*%>", now_fmt, raw)
        raw = re.sub(r"season:\s*\w+", f"season: {season}", raw)
        daily_path.write_text(raw, encoding="utf-8")
    else:
        fallback = (
            f"---\nClass: classDaily\nParent: {sprint_link}\nPinned: false\n"
            f"date: {date_iso}\nday_of_week: {iso_weekday}\nseason: {season}\nday_type: normal\n"
            f"Created: {now_fmt}\nUpdated: {now_fmt}\nArea: Personal\ntags:\n  - daily\nAliases: []\n---\n"
        )
        daily_path.write_text(fallback, encoding="utf-8")

    return {"created": True, "path": str(daily_path)}


def apply_daily_set_args(set_pairs: List[str], dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Aplica mutações diretas no YAML da Daily de hoje a partir de pares 'key=val' ou 'key=+N'.
    Exemplo: ['bio_caffeine_doses=+1', 'exec_deep_work_h=+2', 'bio_training_type=upper']
    """
    ensure_daily_note(dt)
    daily_path = get_daily_path(dt)
    text = daily_path.read_text(encoding="utf-8")
    fm, body = split_frontmatter_and_body(text)
    if not fm:
        return {"status": "error", "message": "Frontmatter da Daily não encontrado."}

    applied: Dict[str, Any] = {}
    for item in set_pairs:
        if "=" not in item:
            continue
        k, raw_v = item.split("=", 1)
        k = k.strip()
        raw_v = raw_v.strip()

        # Suporte a incremento/decremento (+N ou -N)
        if raw_v.startswith("+") or (raw_v.startswith("-") and len(raw_v) > 1 and raw_v[1:].replace(".", "", 1).isdigit()):
            cur_str = extract_yaml_scalar(fm, k) or "0"
            try:
                cur_num = float(cur_str) if cur_str else 0.0
            except ValueError:
                cur_num = 0.0
            try:
                delta = float(raw_v)
                new_num = cur_num + delta
                final_val: Any = int(new_num) if new_num.is_integer() else round(new_num, 2)
            except ValueError:
                final_val = raw_v
        else:
            if raw_v.lower() in ("true", "false"):
                final_val = raw_v.lower() == "true"
            elif raw_v.startswith("[") and raw_v.endswith("]"):
                final_val = raw_v
            else:
                final_val = raw_v

        fm = set_yaml_scalar(fm, k, final_val)
        applied[k] = final_val

    now_fmt = datetime.now().strftime("%d-%m-%Y %H:%M")
    fm = set_yaml_scalar(fm, "Updated", now_fmt)
    if not fm.endswith("\n"):
        fm += "\n"
    if not body.startswith("\n"):
        body = "\n\n" + body.lstrip("\n")
    daily_path.write_text(f"---\n{fm}---{body}", encoding="utf-8")
    return {"status": "ok", "daily_path": str(daily_path), "updated_fields": applied}


def audit_daily_empty_fields(dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Varre o frontmatter da Daily de hoje e separa exatamente os campos preenchidos
    e os CAMPOS_VAZIOS_OBRIGATORIOS por eixo para o tyler-core shutdown.
    """
    ensure_daily_note(dt)
    daily_path = get_daily_path(dt)
    text = daily_path.read_text(encoding="utf-8")
    fm, _ = split_frontmatter_and_body(text)

    try:
        data = yaml.safe_load(fm) or {}
    except Exception:
        data = {}

    missing_by_group: Dict[str, List[str]] = {}
    filled_fields: Dict[str, Any] = {}
    total_missing = 0

    for group, fields in MANDATORY_DAILY_FIELDS.items():
        group_missing: List[str] = []
        for f in fields:
            val = data.get(f)
            # Considera vazio se for None, string vazia, "null", ou bio_meds_taken ainda []
            is_empty = (
                val is None
                or val == ""
                or val == "null"
                or (f == "bio_meds_taken" and (val == [] or val == "[]"))
            )
            if is_empty:
                group_missing.append(f)
                total_missing += 1
            else:
                filled_fields[f] = val
        if group_missing:
            missing_by_group[group] = group_missing

    return {
        "daily_path": str(daily_path),
        "total_mandatory_checked": sum(len(v) for v in MANDATORY_DAILY_FIELDS.values()),
        "total_missing": total_missing,
        "missing_by_group": missing_by_group,
        "filled_sample": filled_fields,
    }


def get_active_cycle_info() -> Dict[str, Any]:
    """Localiza o ciclo com Current: true em Central/Personal/Cycles/ e retorna seus alvos do dia."""
    cycles_dir = CENTRAL_DIR / "Personal" / "Cycles"
    if not cycles_dir.exists():
        return {"name": "None"}

    days_en = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    today_en = days_en[datetime.now().weekday()]

    for p in sorted(cycles_dir.glob("*.md")):
        try:
            txt = p.read_text(encoding="utf-8")
            fm, _ = split_frontmatter_and_body(txt)
            cur_flag = extract_yaml_scalar(fm, "Current")
            if cur_flag and cur_flag.lower() == "true":
                return {
                    "name": p.stem,
                    "path": str(p),
                    "start": extract_yaml_scalar(fm, "Start"),
                    "target": extract_yaml_scalar(fm, "Target"),
                    "today_day": today_en,
                    "today_training": extract_yaml_scalar(fm, today_en),
                    "calories": extract_yaml_scalar(fm, "Calories"),
                    "macros": extract_yaml_scalar(fm, "Macros"),
                    "water": extract_yaml_scalar(fm, "Water"),
                    "sleep_window": extract_yaml_scalar(fm, "Sleep_Window"),
                }
        except Exception:
            continue
    return {"name": "None"}


# ---------------------------------------------------------------------------
# 5. INTEGRAÇÕES EXTERNAS RÁPIDAS (GOOGLE CALENDAR, GTASKS, TYLER-DAILY, GIT)
# ---------------------------------------------------------------------------
def _run_fast_cli(cmd: List[str], timeout: float = 2.5) -> str:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (proc.stdout or "").strip()
    except Exception:
        return ""


def fetch_external_boot_context() -> Dict[str, Any]:
    """
    Executa em paralelo (ThreadPoolExecutor) as consultas enxutas a tyler-daily, gcalendar, gtasks
    e Git PoW para manter o boot rápido (< 6s) e o payload compacto (< 4 KB).
    """
    results: Dict[str, Any] = {
        "telemetry_insights": None,
        "calendar_today": None,
        "tasks_pending": None,
        "git_commits_today": [],
        "git_commits_sprint": [],
    }

    now_dt = datetime.now()
    today_iso = now_dt.strftime("%Y-%m-%d")
    monday_dt = now_dt - timedelta(days=now_dt.isocalendar()[2] - 1)
    monday_iso = monday_dt.strftime("%Y-%m-%d")

    def _get_telemetry() -> Any:
        bin_p = LOCAL_BIN_DIR / "tyler-daily"
        if not bin_p.exists():
            return None
        out = _run_fast_cli([str(bin_p), "--insights-json"], timeout=3.0)
        if not out:
            return None
        try:
            return json.loads(out)
        except Exception:
            return None

    def _get_calendar() -> Any:
        bin_p = LOCAL_BIN_DIR / "gcalendar"
        if not bin_p.exists():
            return None
        out = _run_fast_cli([str(bin_p), "list", "--days", "1"], timeout=6.0)
        if not out:
            return None
        try:
            raw = json.loads(out)
        except Exception:
            return out[:400]
        events_today: List[Dict[str, Any]] = []
        for ev in (raw.get("events") or []):
            st_str = str(ev.get("start") or "")
            if not st_str.startswith(today_iso):
                continue
            end_str = str(ev.get("end") or "")
            t_start = st_str[11:16] if len(st_str) >= 16 else st_str
            t_end = end_str[11:16] if len(end_str) >= 16 else end_str
            item: Dict[str, Any] = {
                "time": f"{t_start}-{t_end}" if t_start and t_end else st_str,
                "summary": ev.get("summary"),
                "cal": ev.get("calendar"),
            }
            if ev.get("meetLink"):
                item["meet"] = ev.get("meetLink")
            events_today.append(item)
        return {
            "is_holiday_today": bool(raw.get("is_holiday_today", False)),
            "holidays_soon": raw.get("holidays") or [],
            "events": events_today,
        }

    def _get_tasks() -> Any:
        bin_p = LOCAL_BIN_DIR / "gtasks"
        if not bin_p.exists():
            return None
        out = _run_fast_cli([str(bin_p), "list"], timeout=3.5)
        if not out:
            return None
        try:
            raw = json.loads(out)
        except Exception:
            return out[:400]
        tasks_list = raw.get("tasks") or []
        tasks_sorted = sorted(
            tasks_list,
            key=lambda t: (0 if t.get("due") else 1, str(t.get("due") or "9999")),
        )
        compact_tasks = [
            {
                "title": (str(t.get("title") or "")[:75] + "...") if len(str(t.get("title") or "")) > 75 else t.get("title"),
                "due": str(t.get("due") or "")[:10] or None,
            }
            for t in tasks_sorted[:8]
        ]
        return {"count": int(raw.get("count", len(tasks_list))), "top_tasks": compact_tasks}

    def _get_git_pow() -> Tuple[List[str], List[str]]:
        commits_today: List[str] = []
        commits_sprint: List[str] = []
        if not CODE_WORKSPACE_DIR.exists():
            return (commits_today, commits_sprint)
        for repo in CODE_WORKSPACE_DIR.iterdir():
            if repo.is_dir() and (repo / ".git").exists():
                out_t = _run_fast_cli(
                    ["git", "-C", str(repo), "log", f"--since={today_iso} 00:00:00", "--oneline"],
                    timeout=1.0,
                )
                if out_t:
                    for line in out_t.splitlines()[:6]:
                        commits_today.append(f"[{repo.name}] {line}")
                out_s = _run_fast_cli(
                    ["git", "-C", str(repo), "log", f"--since={monday_iso} 00:00:00", "--oneline", "-n", "6"],
                    timeout=1.0,
                )
                if out_s:
                    for line in out_s.splitlines():
                        commits_sprint.append(f"[{repo.name}] {line}")
        return (commits_today, commits_sprint[:12])

    with ThreadPoolExecutor(max_workers=4) as pool:
        f_tel = pool.submit(_get_telemetry)
        f_cal = pool.submit(_get_calendar)
        f_tsk = pool.submit(_get_tasks)
        f_git = pool.submit(_get_git_pow)

        results["telemetry_insights"] = f_tel.result()
        results["calendar_today"] = f_cal.result()
        results["tasks_pending"] = f_tsk.result()
        c_today, c_sprint = f_git.result()
        results["git_commits_today"] = c_today
        results["git_commits_sprint"] = c_sprint

    return results


# ---------------------------------------------------------------------------
# 6. AUDITORIA DA CASCATA ANUAL -> MENSAL -> SPRINT
# ---------------------------------------------------------------------------
def check_goals_hierarchy_status(dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Audita a integridade da cascata Anual -> Mensal -> Sprint.
    Verifica quantas metas Horizon: monthly e Horizon: sprint estão in_progress.
    Em segundas-feiras (weekday 1) ou início de mês (dia <= 3), se active_monthly_goals == 0,
    emite alerta 'NO_ACTIVE_MONTHLY_GOALS' para exigir contêineres mensais antes de abrir Sprint.
    """
    target_dt = dt or datetime.now()
    targets_dir = CLASS_FOLDER_MAP.get("classGoal", CENTRAL_DIR / "Personal" / "Targets")
    if not targets_dir.exists():
        return {
            "active_monthly_goals": 0,
            "active_sprint_goals": 0,
            "monthly_goals": [],
            "sprint_goals": [],
            "hierarchy_alert": None,
        }

    monthly_active: List[str] = []
    sprint_active: List[str] = []

    cur_month = target_dt.month
    cur_year = target_dt.year
    iso_year, iso_week, iso_weekday = target_dt.isocalendar()

    for p in targets_dir.glob("*.md"):
        try:
            text = p.read_text(encoding="utf-8")
            if not text.startswith("---"):
                continue
            fm, _ = split_frontmatter_and_body(text)
            status = extract_yaml_scalar(fm, "Status")
            if status != "in_progress":
                continue
            horizon = extract_yaml_scalar(fm, "Horizon")
            deadline_str = extract_yaml_scalar(fm, "Deadline") or ""

            if horizon == "monthly":
                match_month = True
                if deadline_str and "-" in deadline_str:
                    parts = deadline_str.split("-")
                    if len(parts) == 3:
                        try:
                            d_m, d_y = int(parts[1]), int(parts[2])
                            match_month = (d_m == cur_month and d_y == cur_year)
                        except ValueError:
                            pass
                if match_month:
                    monthly_active.append(p.stem)
            elif horizon == "sprint":
                sprint_active.append(p.stem)
        except Exception:
            continue

    hierarchy_alert = None
    if (iso_weekday == 1 or target_dt.day <= 3) and len(monthly_active) == 0:
        hierarchy_alert = "NO_ACTIVE_MONTHLY_GOALS"

    return {
        "active_monthly_goals": len(monthly_active),
        "active_sprint_goals": len(sprint_active),
        "monthly_goals": monthly_active,
        "sprint_goals": sprint_active,
        "hierarchy_alert": hierarchy_alert,
    }


# ---------------------------------------------------------------------------
# 7. DASHBOARD DA SPRINT, AUDITORIA D-1 E INGESTÃO DE CRÔNICA (KERNEL v5.1.5)
# ---------------------------------------------------------------------------
def _extract_section_text(body: str, marker: str) -> str:
    """Extrai o conteúdo de uma seção (ex: **Goal Note:** ou **Project Note:**) antes do bloco dataviewjs/---."""
    if marker not in body:
        return ""
    after = body.split(marker, 1)[1]
    for stop in ("\n```dataviewjs", "\n---"):
        if stop in after:
            after = after.split(stop, 1)[0]
    lines = [ln.rstrip() for ln in after.strip().splitlines()]
    return "\n".join(lines).strip()


def get_active_goals_and_projects(dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Lê metas sprint/monthly (`in_progress` e `paused`) com corpo completo e projetos vinculados.
    Metas cuja `Deadline` já venceu ficam em `expired_goals` para aviso no boot.
    """
    targets_dir = CLASS_FOLDER_MAP.get("classGoal", CENTRAL_DIR / "Personal" / "Targets")
    active_targets: List[Dict[str, Any]] = []
    expired_goals: List[Dict[str, Any]] = []
    referenced_links: set[str] = set()
    today_date = (dt or datetime.now()).date()

    if targets_dir.exists():
        for p in sorted(targets_dir.glob("*.md")):
            try:
                text = p.read_text(encoding="utf-8")
                if not text.startswith("---"):
                    continue
                fm, body = split_frontmatter_and_body(text)
                status = extract_yaml_scalar(fm, "Status")
                if status not in ("in_progress", "paused"):
                    continue
                horizon = extract_yaml_scalar(fm, "Horizon")
                if horizon not in ("sprint", "monthly"):
                    continue

                cur_val = extract_yaml_scalar(fm, "Current") or "0"
                tgt_val = extract_yaml_scalar(fm, "Target") or "0"
                prog_val = extract_yaml_scalar(fm, "Progress") or "0"
                unit = extract_yaml_scalar(fm, "Unit") or ""
                parent_raw = extract_yaml_scalar(fm, "Parent") or ""
                priority_raw = extract_yaml_scalar(fm, "Priority") or ""
                deadline_raw = extract_yaml_scalar(fm, "Deadline") or ""

                is_expired = False
                if deadline_raw:
                    for fmt in ("%d-%m-%Y", "%Y-%m-%d"):
                        try:
                            if datetime.strptime(deadline_raw.strip(), fmt).date() < today_date:
                                is_expired = True
                            break
                        except ValueError:
                            continue

                if is_expired:
                    expired_goals.append({
                        "title": p.stem,
                        "status": status,
                        "horizon": horizon,
                        "deadline": deadline_raw,
                    })
                    continue

                goal_note = _extract_section_text(body, "**Goal Note:**")
                done_cnt = sum(1 for line in body.splitlines() if line.strip().startswith("- [x]"))
                todo_cnt = sum(1 for line in body.splitlines() if line.strip().startswith("- [ ]"))

                for lk in re.findall(r"\[\[([^\]]+)\]\]", f"{parent_raw}\n{goal_note}"):
                    referenced_links.add(lk.split("|", 1)[0].strip())

                try:
                    c_num = float(cur_val)
                    c_val: Any = int(c_num) if c_num.is_integer() else round(c_num, 2)
                except ValueError:
                    c_val = cur_val

                try:
                    t_num = float(tgt_val)
                    t_val: Any = int(t_num) if t_num.is_integer() else round(t_num, 2)
                except ValueError:
                    t_val = tgt_val

                try:
                    p_num = float(prog_val)
                    p_val: Any = int(p_num) if p_num.is_integer() else round(p_num, 1)
                except ValueError:
                    p_val = prog_val

                tgt_entry: Dict[str, Any] = {
                    "title": p.stem,
                    "status": status,
                    "horizon": horizon,
                    "priority": priority_raw,
                    "deadline": deadline_raw,
                    "parent": parent_raw,
                    "current": c_val,
                    "target": t_val,
                    "unit": unit,
                    "progress_pct": p_val,
                }
                if done_cnt or todo_cnt:
                    tgt_entry["steps"] = f"{done_cnt}/{done_cnt + todo_cnt}"
                if goal_note:
                    tgt_entry["goal_note"] = goal_note
                active_targets.append(tgt_entry)
            except Exception:
                continue

    active_targets.sort(key=lambda t: (0 if t.get("status") == "in_progress" else 1, -(int(t["priority"]) if str(t.get("priority", "")).isdigit() else 0), t.get("title", "")))

    projects_dir = CLASS_FOLDER_MAP.get("classProject", CENTRAL_DIR / "Professional" / "Projects")
    linked_projects: List[Dict[str, Any]] = []
    if projects_dir.exists():
        for pf in sorted(projects_dir.glob("*.md")):
            try:
                ptxt = pf.read_text(encoding="utf-8")
                if not ptxt.startswith("---"):
                    continue
                pfm, pbody = split_frontmatter_and_body(ptxt)
                pstatus = extract_yaml_scalar(pfm, "Status") or ""
                if pstatus == "in_progress" or pf.stem in referenced_links:
                    pnote = _extract_section_text(pbody, "**Project Note:**")
                    linked_projects.append(
                        {
                            "title": pf.stem,
                            "status": pstatus,
                            "parent": extract_yaml_scalar(pfm, "Parent") or "",
                            "repo": extract_yaml_scalar(pfm, "Repo") or "",
                            "updated": extract_yaml_scalar(pfm, "Updated") or "",
                            "note": pnote,
                        }
                    )
            except Exception:
                continue

    return {"targets": active_targets, "expired_goals": expired_goals, "linked_projects": linked_projects}


def get_sprint_dashboard(dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Retorna o Dashboard Completo da Sprint atual para injeção no boot:
    1. Metas ativas e pausadas (Horizon: sprint/monthly, Status: in_progress/paused) dentro da deadline,
       além de `expired_goals` vencidas após a deadline.
    2. Acumulado real das Dailies da Sprint + week_pulse (Segunda até Hoje).
    """
    target_dt = dt or datetime.now()
    goals_ctx = get_active_goals_and_projects(target_dt)
    active_targets = goals_ctx["targets"]
    expired_goals = goals_ctx["expired_goals"]
    linked_projects = goals_ctx["linked_projects"]

    # Acumulado real das Dailies da Sprint atual (Segunda até Hoje)
    iso_year, iso_week, iso_weekday = target_dt.isocalendar()
    monday_dt = target_dt - timedelta(days=iso_weekday - 1)
    monday_iso = monday_dt.strftime("%Y-%m-%d")

    total_deep_work = 0.0
    screen_times: List[float] = []
    temperance_clean_days = 0
    workouts_count = 0
    poly_days = 0
    days_analyzed: List[str] = []
    per_day: List[Dict[str, Any]] = []
    focus_counts: Dict[str, int] = {}

    for d in range(iso_weekday):
        cur_day_dt = monday_dt + timedelta(days=d)
        d_path = get_daily_path(cur_day_dt)
        date_str = cur_day_dt.strftime("%d-%m-%Y")
        if d_path.exists():
            days_analyzed.append(date_str)
            try:
                txt = d_path.read_text(encoding="utf-8")
                fm, _ = split_frontmatter_and_body(txt)
                dw_val: Optional[float] = None
                dw_s = extract_yaml_scalar(fm, "exec_deep_work_h")
                if dw_s:
                    try:
                        dw_val = float(dw_s)
                        total_deep_work += dw_val
                    except ValueError:
                        pass

                st_val: Optional[float] = None
                st_s = extract_yaml_scalar(fm, "exec_screen_time_h")
                if st_s:
                    try:
                        st_val = float(st_s)
                        screen_times.append(st_val)
                    except ValueError:
                        pass

                temp_s = extract_yaml_scalar(fm, "cog_temperance")
                if temp_s and str(temp_s).strip() == "5":
                    temperance_clean_days += 1

                tr_s = extract_yaml_scalar(fm, "bio_training_type") or ""
                if tr_s and str(tr_s).lower().strip() not in ("none", "null", "", "rest", "[]"):
                    workouts_count += 1

                poly_s = (extract_yaml_scalar(fm, "poly_depth") or "none").strip()
                if poly_s and poly_s not in ("none", "null", ""):
                    poly_days += 1

                # Parse exec_focus_areas compactly
                areas_raw = extract_yaml_scalar(fm, "exec_focus_areas") or "[]"
                try:
                    areas_list = json.loads(areas_raw) if areas_raw.startswith("[") else []
                except Exception:
                    areas_list = [a.strip().strip('"').strip("'") for a in areas_raw.strip("[]").split(",") if a.strip()]
                for a in areas_list:
                    focus_counts[a] = focus_counts.get(a, 0) + 1

                ship_s = extract_yaml_scalar(fm, "exec_shipped")
                crav_s = extract_yaml_scalar(fm, "cog_craving")
                dop_s = extract_yaml_scalar(fm, "bh_cheap_dopamine")
                shiny_s = extract_yaml_scalar(fm, "bh_shiny_object")

                day_row: Dict[str, Any] = {"d": cur_day_dt.strftime("%d-%m")}
                if dw_val is not None:
                    day_row["dw"] = dw_val
                if st_val is not None:
                    day_row["scr"] = st_val
                if areas_list:
                    day_row["areas"] = areas_list
                if ship_s:
                    day_row["ship"] = ship_s.lower() == "true"
                if tr_s and tr_s not in ("", "null"):
                    day_row["train"] = tr_s
                if poly_s and poly_s != "":
                    day_row["poly"] = poly_s
                if crav_s:
                    day_row["crav"] = crav_s
                if dop_s:
                    day_row["dop"] = dop_s
                if shiny_s and shiny_s.lower() == "true":
                    day_row["shiny"] = True
                per_day.append(day_row)
            except Exception:
                continue

    avg_screen = round(sum(screen_times) / len(screen_times), 1) if screen_times else 0.0

    # Resumo semanal dos eventos SQLite para confronto autônomo no boot
    sprint_events = get_events_range(monday_iso, target_dt.strftime("%Y-%m-%d"))
    ev_by_cat: Dict[str, int] = {}
    highlights: List[str] = []
    for ev in sprint_events:
        cat = str(ev.get("category") or "system")
        ev_by_cat[cat] = ev_by_cat.get(cat, 0) + 1
    for ev in [e for e in sprint_events if e.get("category") in ("work", "temperance", "study", "thought")][-5:]:
        d_short = str(ev.get("date") or "")[5:]
        summ = str(ev.get("summary") or "").strip()
        if len(summ) > 90:
            summ = summ[:87] + "..."
        highlights.append(f"[{d_short} {ev.get('category')}] {summ}")

    return {
        "sprint_id": f"Sprint-{iso_week:02d}",
        "day_of_sprint": f"{iso_weekday}/7",
        "targets": active_targets,
        "expired_goals": expired_goals,
        "linked_projects": linked_projects,
        "metrics_accumulated": {
            "deep_work_total_h": round(total_deep_work, 2),
            "screen_time_avg_h": avg_screen,
            "temperance_clean_days": temperance_clean_days,
            "workouts_done": f"{workouts_count}/4",
            "poly_days": f"{poly_days}/{len(days_analyzed)}",
            "days_analyzed": days_analyzed,
        },
        "week_pulse": {
            "per_day": per_day,
            "focus_days": focus_counts,
            "events_by_cat": ev_by_cat,
            "highlights": highlights,
        },
    }


def audit_yesterday_daily(dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Audita a Daily de ontem (D-1), removendo falsos positivos (Classe A, bio_weight e bio_crash_time).
    """
    now = dt or datetime.now()
    yesterday_dt = now - timedelta(days=1)
    yesterday_iso = yesterday_dt.strftime("%Y-%m-%d")
    yesterday_daily_path = get_daily_path(yesterday_dt)

    excluded = set(AUTO_SENSOR_FIELDS) | {"bio_weight", "bio_crash_time"}
    audit_res = audit_daily_empty_fields(yesterday_dt)
    empty_fields: List[str] = []
    for g, fields in audit_res.get("missing_by_group", {}).items():
        for f in fields:
            if f not in excluded:
                empty_fields.append(f)

    the_day_excerpt = ""
    if yesterday_daily_path.exists():
        txt = yesterday_daily_path.read_text(encoding="utf-8")
        if "**The Day (AI):**" in txt:
            after = txt.split("**The Day (AI):**", 1)[1]
            full_td = after.split("\n---\n", 1)[0].strip() if "\n---\n" in after else after.strip()
            if len(full_td) > 360:
                the_day_excerpt = "..." + full_td[-357:]
            else:
                the_day_excerpt = full_td

    yesterday_events = get_day_events(yesterday_iso)
    last_5_events = yesterday_events[-5:] if len(yesterday_events) > 5 else yesterday_events

    return {
        "yesterday_date": yesterday_iso,
        "exists": yesterday_daily_path.exists(),
        "empty_mandatory_fields": empty_fields,
        "empty_count": len(empty_fields),
        "the_day_excerpt": the_day_excerpt,
        "last_events": [
            f"[{e['time']}] [{e['category'].upper()}] {(e['summary'][:120] + '...') if len(e['summary']) > 120 else e['summary']}"
            for e in last_5_events
        ],
    }


def get_the_day_text_and_word_count(daily_path: Path) -> Tuple[str, int]:
    """
    Retorna o texto da seção **The Day (AI):** e a contagem de palavras.
    """
    if not daily_path.exists():
        return ("", 0)
    content = daily_path.read_text(encoding="utf-8")
    if "**The Day (AI):**" not in content:
        return ("", 0)
    marker = "**The Day (AI):**"
    _, after = content.split(marker, 1)
    sep_match = re.search(r"\n---\s*\n🔗 Aliases:", after)
    if sep_match:
        the_day_body = after[: sep_match.start()]
    else:
        sep_idx = after.find("\n---\n")
        if sep_idx != -1:
            the_day_body = after[:sep_idx]
        else:
            the_day_body = after
    body = the_day_body.strip()
    words = len(body.split()) if body else 0
    return (body, words)


def append_the_day_chronicle(daily_path: Path, paragraph: str, overwrite: bool = False) -> bool:
    """
    Grava ou acumula um parágrafo narrativo analítico (voz observacional do Tyler)
    na seção **The Day (AI):** da Daily de hoje, preservando rigorosamente a integridade
    da seção <u>Write away:</u>.
    """
    if not daily_path.exists() or not paragraph.strip():
        return False

    content = daily_path.read_text(encoding="utf-8")
    if "**The Day (AI):**" not in content:
        return False

    marker = "**The Day (AI):**"
    before, after = content.split(marker, 1)

    sep_match = re.search(r"\n---\s*\n🔗 Aliases:", after)
    if sep_match:
        the_day_body = after[: sep_match.start()]
        rest = after[sep_match.start() :]
    else:
        sep_idx = after.find("\n---\n")
        if sep_idx != -1:
            the_day_body = after[:sep_idx]
            rest = after[sep_idx:]
        else:
            the_day_body = after
            rest = ""

    clean_para = paragraph.strip()
    if overwrite or not the_day_body.strip():
        new_the_day = f"\n{clean_para}\n\n"
    else:
        new_the_day = f"{the_day_body.rstrip()}\n\n{clean_para}\n\n"

    new_content = f"{before}{marker}{new_the_day}{rest.lstrip()}"
    daily_path.write_text(new_content, encoding="utf-8")
    return True


# ---------------------------------------------------------------------------
# 8. HELPERS DO SHUTDOWN v5.3 (BLOCOS HUMANOS, FARMACOLOGIA & HOT PALACE)
# ---------------------------------------------------------------------------
def get_expected_meds_for_weekday(dt: Optional[datetime] = None) -> Dict[str, Any]:
    """Retorna o protocolo diário de suplementos/fármacos configurável via TYLER_DAILY_PROTOCOL."""
    target_dt = dt or datetime.now()
    days_pt = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
    raw_proto = os.getenv("TYLER_DAILY_PROTOCOL", "").strip()
    protocol = [p.strip() for p in raw_proto.split(",") if p.strip()] if raw_proto else ["vitamina_d", "creatina"]
    return {
        "day": days_pt[target_dt.weekday()],
        "protocol": protocol,
        "note": "Protocolo configurável via variável de ambiente TYLER_DAILY_PROTOCOL.",
    }


def group_shutdown_missing_fields(strict_missing: List[str], dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Agrupa os campos faltantes de STRICT_HUMAN_FIELDS nos 5 micro-blocos conversacionais humanos
    (corpo_e_remedios, foco_e_telas, energia_e_cabeca, temperanca_e_friccoes, habitos) + opcionais.
    """
    optional_set = {"bio_weight", "bio_crash_time"}
    corpo_set = {
        "bio_bed_time", "bio_wake_time", "bio_sleep_quality", "bio_sleep_inertia",
        "bio_sleep_interruptions", "bio_last_meal_time", "bio_meds_taken",
        "bio_skin_barrier", "bio_gut_state", "bio_discomfort", "bio_symptoms",
        "bio_caffeine_doses", "bio_late_caffeine", "bio_alcohol",
        "bio_training_type", "bio_training_load",
    }
    foco_set = {
        "exec_deep_work_h", "exec_screen_time_h", "exec_cognitive_load",
        "exec_flow_state", "exec_fragmentation", "exec_leverage",
    }
    energia_cabeca_set = {
        "cog_day_rating", "cog_mood", "cog_energy", "cog_drive", "cog_drive_source",
        "cog_clarity", "cog_confidence", "cog_competence", "cog_ram_load", "cog_autonomy",
    }
    temperanca_friccoes_set = {
        "cog_craving", "cog_anxiety", "cog_rumination", "cog_validation_hunger",
        "cog_temperance", "cog_stress_source", "bh_cheap_dopamine",
        "bh_shiny_object", "bh_temperance_breach", "cog_hunger", "cog_libido",
        "cog_social_battery",
    }
    habitos_set = {
        "h_clean_diet", "h_nutrition_goal", "h_water_goal", "h_creatine",
        "h_sunlight_am", "h_clean_qg", "h_spiritual_anchor", "h_wind_down",
    }

    corpo = [f for f in strict_missing if f in corpo_set]
    foco = [f for f in strict_missing if f in foco_set]
    energia_cabeca = [f for f in strict_missing if f in energia_cabeca_set]
    temperanca_friccoes = [f for f in strict_missing if f in temperanca_friccoes_set]
    habitos = [f for f in strict_missing if f in habitos_set]
    opcionais = [f for f in strict_missing if f in optional_set]

    meds_info = get_expected_meds_for_weekday(dt)

    return {
        "corpo_e_remedios": {
            "missing": corpo,
            "optional_checks": opcionais,
            "expected_meds_today": meds_info,
        },
        "foco_e_telas": foco,
        "energia_e_cabeca": energia_cabeca,
        "temperanca_e_friccoes": temperanca_friccoes,
        "habitos": habitos,
    }


def get_hot_palace_last_updated() -> Optional[str]:
    """Retorna a data/hora de última atualização do state/memory_hot_palace.md."""
    hp_path = SKILL_ROOT / "state" / "memory_hot_palace.md"
    if not hp_path.exists():
        return None
    try:
        txt = hp_path.read_text(encoding="utf-8")
        fm, _ = split_frontmatter_and_body(txt)
        return extract_yaml_scalar(fm, "Updated") or None
    except Exception:
        return None


def get_today_git_commits(dt: Optional[datetime] = None) -> List[str]:
    """Lista commits da data alvo nos repositórios em CODE_WORKSPACE_DIR."""
    commits: List[str] = []
    if not CODE_WORKSPACE_DIR.exists():
        return commits
    today_iso = (dt or datetime.now()).strftime("%Y-%m-%d")
    for repo in CODE_WORKSPACE_DIR.iterdir():
        if repo.is_dir() and (repo / ".git").exists():
            out = _run_fast_cli(
                ["git", "-C", str(repo), "log", f"--since={today_iso} 00:00:00", "--oneline"],
                timeout=1.0,
            )
            if out:
                for line in out.splitlines()[:6]:
                    commits.append(f"[{repo.name}] {line}")
    return commits


def build_sprint_ascii_charts(
    sprint_dashboard: Dict[str, Any],
    today_overrides: Optional[Dict[str, Any]] = None,
    target_overrides: Optional[Dict[str, Dict[str, Any]]] = None,
    dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    """
    Gerador determinístico de matriz vertical ASCII fixa (10 blocos) + barras compactas
    das metas Priority 5 / com progresso (>0%) e linha única para metas zeradas.
    """
    target_dt = dt or datetime.now()
    today_short = target_dt.strftime("%d-%m")
    year_num = target_dt.year
    wd_labels = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]

    per_day_raw = list((sprint_dashboard.get("week_pulse") or {}).get("per_day") or [])
    per_day = [dict(row) for row in per_day_raw]

    if today_overrides:
        found_today = False
        for row in per_day:
            if row.get("d") == today_short:
                if "exec_deep_work_h" in today_overrides:
                    row["dw"] = float(today_overrides["exec_deep_work_h"])
                if "exec_screen_time_h" in today_overrides:
                    row["scr"] = float(today_overrides["exec_screen_time_h"])
                if "cog_craving" in today_overrides:
                    row["crav"] = today_overrides["cog_craving"]
                if "bh_cheap_dopamine" in today_overrides:
                    row["dop"] = today_overrides["bh_cheap_dopamine"]
                found_today = True
                break
        if not found_today:
            per_day.append(
                {
                    "d": today_short,
                    "dw": float(today_overrides.get("exec_deep_work_h", 0.0)),
                    "scr": float(today_overrides.get("exec_screen_time_h", 0.0)),
                    "crav": today_overrides.get("cog_craving"),
                    "dop": today_overrides.get("bh_cheap_dopamine"),
                }
            )

    def _bar10(val: float, max_val: float = 10.0) -> str:
        n = max(0, min(10, int(round((val / max_val) * 10))))
        return "█" * n + "░" * (10 - n)

    def _day_tag(d_short: str, idx: int) -> str:
        try:
            parsed = datetime.strptime(f"{d_short}-{year_num}", "%d-%m-%Y")
            return wd_labels[parsed.weekday()]
        except Exception:
            return wd_labels[idx % 7]

    lines: List[str] = [
        "Dia │ Deep Work        │ Tela Cel.        │ Dop / Crav",
        "────┼──────────────────┼──────────────────┼───────────",
    ]

    for idx, row in enumerate(per_day):
        tag = _day_tag(str(row.get("d") or ""), idx)
        dw_v = row.get("dw")
        scr_v = row.get("scr")
        crav_v = row.get("crav")
        dop_v = row.get("dop")

        if dw_v is not None:
            dw_f = float(dw_v)
            dw_col = f"{_bar10(dw_f, 10.0)} {dw_f:4.1f}h"
        else:
            dw_col = f"{'░' * 10}   -- "

        if scr_v is not None:
            scr_f = float(scr_v)
            scr_col = f"{_bar10(scr_f, 10.0)} {scr_f:4.1f}h"
        else:
            scr_col = f"{'░' * 10}   -- "

        if dop_v is not None or crav_v is not None:
            d_i = int(float(dop_v)) if dop_v is not None else 0
            c_i = int(float(crav_v)) if crav_v is not None else 0
            dc_col = f"{d_i} / {c_i}"
        else:
            dc_col = "-- / --"

        lines.append(f"{tag} │ {dw_col:<16} │ {scr_col:<16} │ {dc_col}")

    priority_bars: List[str] = []
    zeroed_names: List[str] = []

    for t in (sprint_dashboard.get("targets") or []):
        if t.get("horizon") != "sprint":
            continue
        title = str(t.get("title") or "")
        prio = str(t.get("priority") or "").strip()
        cur = t.get("current", 0)
        tgt = t.get("target", 1)
        pct = float(t.get("progress_pct", 0) or 0)
        if target_overrides and title in target_overrides:
            ov = target_overrides[title]
            cur = ov.get("current", cur)
            tgt = ov.get("target", tgt)
            pct = float(ov.get("progress_pct", pct))

        is_p5 = prio == "5"
        has_progress = pct > 0 or (isinstance(cur, (int, float)) and cur > 0)
        if is_p5 or has_progress:
            filled = max(0, min(8, int(round((pct / 100.0) * 8))))
            bar = "█" * filled + "░" * (8 - filled)
            priority_bars.append(f"{title:<31} [{bar}] {int(round(pct)):>3}% ({cur}/{tgt})")
        else:
            zeroed_names.append(title)

    zeroed_summary = f"Zeradas (0%): {' · '.join(zeroed_names)}" if zeroed_names else ""

    return {
        "matrix": "\n".join(lines),
        "priority_bars": priority_bars,
        "zeroed_summary": zeroed_summary,
    }
