---
Created: 30-10-2026 18:55
Updated: 30-11-2026 21:23
Area: Agents
---

**SOP 05: TELEMETRIA DETERMINÍSTICA, DELTAS % & DRIVERS CAUSAIS (`tyler-daily` + `tyler-core`)**
Manual algorítmico seco para execução dos motores estatísticos e preditivos sobre as Daily Notes (`classDaily`).
- **Dependências (SSOT):** `resources/daily_yaml_schema.md` (especificação completa dos 7 eixos e 85 propriedades da Daily v5.0).

---

**1. ARQUITETURA CLI-FIRST & MOTORES DE CÁLCULO**

| Executável / Módulo | Escopo de Operação | Latência / Frequência |
| :--- | :--- | :--- |
| `tyler-daily [--insights-json \| --project-48h --json \| --predict \| --json]` | Lê SQLite histórico + `Journal/`; `--insights-json` entrega `context_72h` (contadores duplos, vale tônico 48–72h, choques familiares e sono), `key_deltas` (com `prev_date`/`gap_days`), tendências contínuas 3–7d e drivers $T_0$/$T-1$; `--project-48h` projeta alavancas acionáveis para 24h–48h. | < 150 ms no `boot`, `shutdown` e `debrief`. |
| `telemetry-auditor [--days 7 \| --month YYYY-MM]` | Agrega somas, médias, desvios e anomalias das 85 propriedades nos 4 Eixos para fechamentos de Sprint e Mês (`SOP 02`). | < 100 ms em revisões periódicas. |
| `tyler-core weather-sync` | Coleta METAR `LOCAL_METAR` + Open-Meteo (`direct_radiation` + trava pré-17h) para Local, gravando em `weather_log` e na Daily. | Automático às 05h, 07h, 14h e 21h (systemd) e no `boot`/`shutdown`. |

---

**2. REGRAS ESTATÍSTICAS, FILTRO CAUSAL & TRADUÇÃO HUMANA**
1. **Unificação Live + Saneamento:** `daily_telemetry.py` carrega `vault_deep_graph.sqlite`, sobrepõe a varredura ao vivo de `Journal/**/*.md` e normaliza legados fora de escala (ex: minutos de sono >24, ratings >5) ignorando templates vazios.
2. **Contexto 72h, Tendências & Deltas %:** `context_72h` audita os últimos 3 dias para sinalizar janela ativa de vale dopaminérgico pós-estímulo visual/fissura (`dopamine_trough_72h_active`), contadores duplos (consistência física vs. higiene digital), choques familiares e dias *off*. `active_trends` exige espaçamento `<= 2d` inclusive entre os dois últimos pontos; `key_deltas` expõe `prev_date` e `gap_days` para impedir falsas comparações com dias *off*.
3. **Drivers & Projeção 48h (`ACTIONABLE_LEVERS`):** Calcula Pearson ($|r| \ge 0.35$, $n \ge 8$) em $T_0$, Lag-1 e Lag-2 filtrando apenas alavancas acionáveis (sono, treino, tela, dopamina barata, brechas/nível de disciplina, fissura e foco). Na fala com o usuário, **nunca vazar** `r`, `n`, `σ`, `Lag-1/2`, `T+1/2` ou chaves YAML — traduzir força em linguagem humana (*"quase sempre"* vs. *"tende a puxar"*).
