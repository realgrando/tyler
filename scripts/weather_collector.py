#!/usr/bin/env python3
"""
scripts/weather_collector.py — Coletor Biometeorológico Automático (Open-Meteo API)
===================================================================================
Busca condição climática, temperaturas mín/máx, umidade relativa, delta barométrico (24h),
índice de qualidade do ar/pólen e horas de luz solar via Open-Meteo (sem API key) e injeta
automaticamente os campos env_* no frontmatter YAML da Daily do Obsidian.

Configuração via variáveis de ambiente:
  TYLER_LAT       Latitude (padrão: -23.5505)
  TYLER_LON       Longitude (padrão: -46.6333)
  TYLER_TIMEZONE  Timezone IANA (padrão: America/Sao_Paulo)
  TYLER_VAULT_PATH Caminho do Obsidian Vault
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

LAT = float(os.getenv("TYLER_LAT", "-23.5505"))
LON = float(os.getenv("TYLER_LON", "-46.6333"))
TIMEZONE = os.getenv("TYLER_TIMEZONE", "America/Sao_Paulo")


def wmo_to_enum(code: int, sun_ratio: float) -> str:
    if code >= 95:
        return "storm"
    if code in (45, 48):
        return "fog"
    if (51 <= code <= 67) or (80 <= code <= 82):
        return "rain"
    if code in (0, 1) or sun_ratio >= 0.65:
        return "sun"
    return "cloudy"


def fetch_biometeorology(lat: float = LAT, lon: float = LON, tz: str = TIMEZONE) -> Dict[str, Any]:
    tz_enc = urllib.parse.quote(tz, safe="")
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        f"&daily=weather_code,temperature_2m_max,temperature_2m_min,daylight_duration,sunshine_duration"
        f"&hourly=relative_humidity_2m,surface_pressure"
        f"&timezone={tz_enc}&past_days=1&forecast_days=1"
    )
    with urllib.request.urlopen(url, timeout=12) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    daily = data.get("daily", {})
    hourly = data.get("hourly", {})

    idx = -1  # Hoje (past_days=1 -> [ontem, hoje])
    wmo = int((daily.get("weather_code") or [0])[idx])
    t_min = round(float((daily.get("temperature_2m_min") or [0.0])[idx]), 1)
    t_max = round(float((daily.get("temperature_2m_max") or [0.0])[idx]), 1)
    daylight_s = float((daily.get("daylight_duration") or [43200.0])[idx])
    sunshine_s = float((daily.get("sunshine_duration") or [21600.0])[idx])
    sun_ratio = sunshine_s / daylight_s if daylight_s > 0 else 0.5

    hums = [h for h in (hourly.get("relative_humidity_2m") or [])[-24:] if h is not None]
    hum_avg = round(sum(hums) / len(hums)) if hums else 60

    press = [p for p in (hourly.get("surface_pressure") or []) if p is not None]
    p_delta = round(press[-1] - press[-25], 1) if len(press) >= 25 else 0.0

    aqi_val = 20
    try:
        aqi_url = (
            f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lon}"
            f"&hourly=european_aqi&timezone={tz_enc}&forecast_days=1"
        )
        with urllib.request.urlopen(aqi_url, timeout=8) as r2:
            aq = json.loads(r2.read().decode("utf-8"))
            vals = [v for v in (aq.get("hourly", {}).get("european_aqi") or []) if v is not None]
            if vals:
                aqi_val = round(sum(vals) / len(vals))
    except Exception:
        pass

    return {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "env_weather": wmo_to_enum(wmo, sun_ratio),
        "env_temp_min": t_min,
        "env_temp_max": t_max,
        "env_humidity_avg": hum_avg,
        "env_pressure_delta": p_delta,
        "env_aqi_pollen": aqi_val,
        "env_daylight_h": round(daylight_s / 3600.0, 2),
    }


def inject_env_into_daily(daily_path: Path, telemetry: Dict[str, Any]) -> bool:
    if not daily_path.is_file():
        return False
    text = daily_path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return False
    parts = text.split("---", 2)
    if len(parts) < 3:
        return False
    fm = parts[1]
    for key in (
        "env_weather", "env_temp_min", "env_temp_max",
        "env_humidity_avg", "env_pressure_delta", "env_aqi_pollen", "env_daylight_h",
    ):
        if key not in telemetry:
            continue
        val = telemetry[key]
        pattern = re.compile(rf"^({re.escape(key)}:\s*).*$", re.M)
        if pattern.search(fm):
            fm = pattern.sub(rf"\\g<1>{val}", fm, count=1)
    daily_path.write_text(f"---{fm}---{parts[2]}", encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Coletor Biometeorológico Open-Meteo -> Daily YAML")
    parser.add_argument("--inject", type=str, help="Caminho da nota Daily (.md) para injetar env_*")
    parser.add_argument("--json", action="store_true", help="Imprimir telemetria em JSON")
    args = parser.parse_args()

    telemetry = fetch_biometeorology()
    if args.inject:
        target = Path(args.inject)
        if inject_env_into_daily(target, telemetry):
            print(f"[OK] Telemetria biometeorológica injetada em {target.name}")
    if args.json or not args.inject:
        print(json.dumps(telemetry, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
