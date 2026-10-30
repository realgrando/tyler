#!/usr/bin/env python3
"""
Weather Collector - Telemetria Biometeorológica Automatizada (Open-Meteo)
Utiliza a API pública e 100% gratuita do Open-Meteo (não requer chave de API).
Permite configurar latitude/longitude para injetar clima no frontmatter da Daily Note.
"""

import sys
import json
import argparse
import urllib.request
from datetime import datetime
from pathlib import Path

# Coordenadas padrão (personalize ou passe via flags --lat e --lon)
DEFAULT_LAT = -23.5505  # Ex: São Paulo
DEFAULT_LON = -46.6333
DEFAULT_TZ = "America%2FSao_Paulo"

def map_weather_code(code: int) -> str:
    """Mapeia os códigos WMO do Open-Meteo para os valores da enum do Vault."""
    if code == 0:
        return "sun"
    elif code in (1, 2, 3):
        return "cloudy"
    elif code in (45, 48):
        return "fog"
    elif code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "rain"
    elif code in (95, 96, 99):
        return "storm"
    return "cloudy"

def fetch_weather(lat: float, lon: float, tz: str):
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        f"&daily=weathercode,temperature_2m_max,temperature_2m_min,relative_humidity_2m_mean,"
        f"surface_pressure_mean,daylight_duration&timezone={tz}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Personal-OS/3.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())

def fetch_air_quality(lat: float, lon: float, tz: str):
    url = (
        f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lon}"
        f"&current=european_aqi,pm10,pm2_5&timezone={tz}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Personal-OS/3.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())

def inject_daily(file_path: Path, data: dict):
    if not file_path.exists():
        print(f"[!] Arquivo não encontrado: {file_path}")
        return False

    content = file_path.read_text(encoding="utf-8")
    lines = content.split("\n")
    new_lines = []
    in_yaml = False

    for line in lines:
        if line.strip() == "---":
            in_yaml = not in_yaml
            new_lines.append(line)
            continue

        if in_yaml:
            parts = line.split(":", 1)
            if len(parts) == 2:
                key = parts[0].strip()
                if key in data and data[key] is not None:
                    new_lines.append(f"{key}: {data[key]}")
                    continue

        new_lines.append(line)

    file_path.write_text("\n".join(new_lines), encoding="utf-8")
    print(f"[✓] Clima injetado com sucesso em: {file_path}")
    return True

def main():
    parser = argparse.ArgumentParser(description="Coletor de Clima Open-Meteo para Daily Notes")
    parser.add_argument("--lat", type=float, default=DEFAULT_LAT, help="Latitude")
    parser.add_argument("--lon", type=float, default=DEFAULT_LON, help="Longitude")
    parser.add_argument("--tz", type=str, default=DEFAULT_TZ, help="Timezone (URL encoded)")
    parser.add_argument("--inject", type=str, help="Caminho do arquivo Markdown da Daily Note para injeção")
    args = parser.parse_args()

    try:
        w_data = fetch_weather(args.lat, args.lon, args.tz)
        daily = w_data.get("daily", {})

        weather_code = daily.get("weathercode", [0])[0]
        weather_enum = map_weather_code(weather_code)
        t_max = daily.get("temperature_2m_max", [0])[0]
        t_min = daily.get("temperature_2m_min", [0])[0]
        humidity = daily.get("relative_humidity_2m_mean", [0])[0]
        pressure = daily.get("surface_pressure_mean", [0])[0]
        daylight = daily.get("daylight_duration", [0])[0] / 3600.0

        aqi_val = 20
        try:
            aq_data = fetch_air_quality(args.lat, args.lon, args.tz)
            aqi_val = aq_data.get("current", {}).get("european_aqi", 20)
        except Exception:
            pass

        payload = {
            "env_weather": weather_enum,
            "env_temp_min": round(t_min, 1),
            "env_temp_max": round(t_max, 1),
            "env_humidity_avg": round(humidity, 1),
            "env_pressure_delta": round(pressure, 1),
            "env_daylight_h": round(daylight, 1),
            "env_aqi_pollen": aqi_val
        }

        print("[+] Telemetria Coletada:")
        print(json.dumps(payload, indent=2))

        if args.inject:
            inject_daily(Path(args.inject), payload)

    except Exception as e:
        print(f"[!] Erro ao coletar telemetria: {e}")

if __name__ == "__main__":
    main()
