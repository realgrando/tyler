# T.Y.L.E.R — MARK III

> Biometeorologia automática via Open-Meteo injetando variáveis ambientais direto na Daily.

`branch: mark-3` · `28/10/2026` · [main](https://github.com/realgrando/tyler) · [← mark-2](https://github.com/realgrando/tyler/tree/mark-2) · **mark-3** · [mark-4 →](https://github.com/realgrando/tyler/tree/mark-4) · [MIT](LICENSE)

---

## O que mudou (MARK III)

Se a meta iniciada no **MARK II** era coletar o máximo possível de sinais reais para descobrir o que derruba ou eleva energia, sono e foco, faltava uma camada invisível mas pesada: o **ambiente físico**. Variação brusca de pressão atmosférica, umidade seca, amplitude térmica e horas de luz solar mexem diretamente em letargia, pele, rinite e disposição — e preencher isso na mão todo dia seria inviável. No **MARK III** o Tyler ganhou coleta automática de biometeorologia rodando via Open-Meteo (sem API key) e escrevendo os 7 campos `env_*` direto no frontmatter da Daily.

---

## O que entra nesta versão

- **Coletor Biometeorológico (`scripts/weather_collector.py`):**
  - Consulta previsão e histórico de 24h via Open-Meteo + qualidade do ar (`european_aqi`), configurável via `TYLER_LAT`, `TYLER_LON` e `TYLER_TIMEZONE`.
  - Traduz código WMO + razão de insolação (`sunshine / daylight`) para o enum limpo (`sun | cloudy | rain | storm | fog`).
  - Calcula `env_pressure_delta` (variação barométrica em hPa nas últimas 24h), `env_humidity_avg`, `env_temp_min`, `env_temp_max`, `env_aqi_pollen` e `env_daylight_h`.
  - Injeta os valores direto no YAML da Daily ativa com `--inject <caminho_da_daily.md>` ou devolve JSON limpo com `--json`.

---

## Setup Local

```bash
git clone -b mark-3 https://github.com/realgrando/tyler.git
export TYLER_LAT="-23.5505"
export TYLER_LON="-46.6333"
python3 scripts/weather_collector.py --json
python3 scripts/weather_collector.py --inject "/caminho/para/Daily.md"
```

---

## Próximos Passos

Com a base de dados estruturada (MARK II) e as variáveis ambientais entrando sozinhas todo dia (MARK III), o cofre finalmente deixa de ser só arquivo de registro e acumula massa crítica real. O próximo salto no **MARK IV** é construir o motor de **BI e correlações estatísticas** no terminal para parar de analisar a própria rotina no achismo e deixar a matemática mostrar o que realmente puxa performance ou gera queda.
