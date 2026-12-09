# T.Y.L.E.R — MARK IV

> Motor próprio de BI e análise estatística no terminal cruzando sono, treino, tela, clima e foco.

`branch: mark-4` · `30/10/2026` · [main](https://github.com/realgrando/tyler) · [← mark-3](https://github.com/realgrando/tyler/tree/mark-3) · **mark-4** · [mark-5 →](https://github.com/realgrando/tyler/tree/mark-5) · [MIT](LICENSE)

---

## O que mudou (MARK IV)

Acumular 80+ variáveis por dia só vale a pena se o sistema devolve clareza real em cima delas. No **MARK IV** nasceu o **motor de BI do Tyler**: em vez de pedir para a LLM "dar uma olhada nos últimos dias" e inventar conclusões vagas, um motor determinístico em Python processa toda a série histórica das Dailies, calcula correlações estatísticas reais (incluindo efeito atrasado de 1 e 2 dias), detecta padrões de queda na janela de 72h e entrega gráficos ASCII + diagnósticos objetivos direto no terminal.

---

## O que entra nesta versão

```mermaid
flowchart LR
    D["Dailies YAML + SQLite"] --> BI["daily_telemetry.py"]
    BI --> CORR["Pearson (T0 · Lag-1 · Lag-2)"]
    BI --> CTX["Janela Causal 72h & Tendências"]
    BI --> PROJ["Projeção 48h (Alavancas Acionáveis)"]
    BI --> CHART["Gráficos ASCII no Terminal"]
    SOP["sop_05_telemetry_bi.md"] --> A["Debrief em Linguagem Humana"]
    CORR --> A
    CTX --> A
    PROJ --> A
```

- **Motor Estatístico (`scripts/daily_telemetry.py`):**
  - Calcula correlações de **Pearson** em `T0` (mesmo dia), `Lag-1` (efeito no dia seguinte) e `Lag-2`, filtrando alavancas acionáveis reais (sono, tempo de tela, treino, hábitos, clima) contra resultados (deep work, energia, clareza, nota do dia).
  - **Janela Causal 72h (`context_72h`):** analisa dívida acumulada de sono, picos de estresse e quedas de disciplina nos últimos 3 dias para contextualizar o estado atual.
  - **Gráficos ASCII & Projeção 48h (`--ascii`, `--insights-json`, `--project-48h`):** renderiza curvas recentes direto no terminal e gera JSON estruturado para o fechamento noturno.
- **Protocolo de Tradução (`agent-skill/sops/sop_05_telemetry_bi.md`):** instrui o agente a traduzir os achados matemáticos em leitura clínica e direta — sem jogar jargão estatístico cru no chat.

---

## Setup Local

```bash
git clone -b mark-4 https://github.com/realgrando/tyler.git
export TYLER_VAULT_PATH="$HOME/Documents/Obsidian Vault"
python3 scripts/daily_telemetry.py --insights-json
python3 scripts/daily_telemetry.py --project-48h --json
```

---

## Próximos Passos

Construindo o motor de BI já começa a ficar nítida uma ideia maior: essa inteligência analítica não precisa ficar presa para sempre ao Obsidian — ela já nasce estruturada para um dia operar desacoplada como parte de um sistema bem maior. No curto prazo, porém, faltava enxergar não só os números diários, mas a **saúde viva dos projetos, metas e estudos espalhados pelo cofre** — o que puxa o **MARK V**, dando um sensor térmico para detectar estagnação automaticamente.
