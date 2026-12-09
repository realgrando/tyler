# T.Y.L.E.R — MARK X

> Kernel determinístico unificado (`tyler-core`): boot, ingest, shutdown, debrief, CRUD validado e toda a telemetria compilada em uma única arquitetura Python.

`branch: mark-10` · `21/11/2026` · [main](https://github.com/realgrando/tyler) · [← mark-9](https://github.com/realgrando/tyler/tree/mark-9) · **mark-10** · [MIT](LICENSE)

---

## O que mudou (MARK X)

Chegou o momento em que depender só de prompts e scripts espalhados não escalava mais: toda vez que a IA precisava atualizar YAML, sincronizar clima, checar Anki, rodar o sensor térmico, registrar eventos no SQLite e calcular BI, havia risco de esquecer um passo ou quebrar um formato. No **MARK X** toda a espinha dorsal foi compilada em um **Kernel determinístico único em Python (`tyler-core`)** com ~4.700 linhas modulares — a IA para de fazer trabalho braçal propenso a erro e passa a orquestrar comandos atômicos confiáveis (`boot`, `status`, `ingest`, `shutdown`, `debrief`, `note validate`), garantindo consistência rígida em cada turno.

---

## O que entra nesta versão

```mermaid
flowchart LR
    U["Você (Texto / Voz Offline)"] --> A["Agente Orquestrador"]
    A --> K["bin/tyler-core (core/cli.py)"]
    K --> DB["core/db.py (SQLite WAL)"]
    K --> CRUD["core/vault_crud.py + schema_loader.py"]
    K --> INT["core/integrations.py (Clima · Anki · Git · Daily)"]
    K --> KIN["core/kinetic_bridge.py (Sensor Térmico)"]
    K --> BI["scripts/daily_telemetry.py (BI & Projeção 48h)"]
    CRUD --> V["Obsidian Vault (Camada Markdown)"]
```

- **CLI Unificada (`bin/tyler-core` + `core/cli.py`):**
  - `tyler-core boot` — abre o dia com sincronização de clima, agenda, metas ativas, pendências (`handovers`) e leitura térmica do cofre.
  - `tyler-core ingest` — grava eventos cronológicos no SQLite WAL, atualiza a Daily e dispara *Auto-Wake* em projetos tocados (padrão *Write-Before-Reply*).
  - `tyler-core shutdown` & `tyler-core debrief` — audita campos faltantes, checa o guardião do Anki, renderiza gráficos ASCII do BI e fecha o dia com projeção de 48h.
- **CRUD Validado (`core/vault_crud.py`):** criação, atualização e validação determinística de notas (`note validate --pow`) garantindo aderência estrita às classes e templates.
- **Hub de Integrações (`core/integrations.py`):** centraliza clima Open-Meteo, SQLite do Anki, Proof-of-Work de commits Git, atualização de metas e agrupamento inteligente de perguntas no fechamento noturno.

---

## Setup Local

```bash
git clone -b mark-10 https://github.com/realgrando/tyler.git
export TYLER_VAULT_PATH="$HOME/Documents/Obsidian Vault"
export TYLER_SKILL_DIR="$PWD/agent-skill"
./bin/tyler-core status
./bin/tyler-core boot
```

---

## Próximos Passos

O **MARK X** marca a virada de chave mais importante do projeto até aqui: olhando para o Kernel que acabou de nascer, ficou impossível ignorar que o **Tyler já cresceu para além do Obsidian**. A partir deste ponto nos preparamos oficialmente para aprofundar essa arquitetura e **começar a tirar o Tyler de dentro do Obsidian**, desacoplando o cérebro (banco próprio, motor de BI, memória contínua, RAG vetorial profundo sobre todo o histórico, voz bidirecional em tempo real e interfaces próprias) para transformá-lo em um sistema operacional pessoal independente — um Jarvis de fato, onde o Obsidian deixa de ser o sistema inteiro e passa a ser apenas uma peça opcional do quebra-cabeça.
