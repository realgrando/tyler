# T.Y.L.E.R

> Agente de IA pessoal construído em evolução contínua — do Obsidian AI-First em Markdown até um Kernel determinístico próprio rumo a um sistema operacional pessoal independente.

`branch: main` · [mark-1](https://github.com/realgrando/tyler/tree/mark-1) · ... · [mark-10](https://github.com/realgrando/tyler/tree/mark-10) · [MIT](LICENSE)

---

## Sobre o Projeto

O **T.Y.L.E.R** *(não é o Durden)* nasceu para assumir o trabalho sujo e burocrático do meu Segundo Cérebro no Obsidian e foi evoluindo em saltos arquiteturais reais, versão por versão — exatamente como uma linha de protótipos.

Cada **`MARK`** vive em sua própria branch (com código real, acumulativo e documentado), permitindo acompanhar exatamente o que entrou em cada fase, qual gargalo ela resolveu e como o sistema foi deixando de ser apenas uma skill para o Obsidian para se preparar para virar algo muito maior e desacoplado.

---

## Linha Evolutiva (Branches)

| Versão | Data | Branch | Salto Arquitetural |
| :--- | :--- | :--- | :--- |
| **MARK I** | `25/10/2026` | [`mark-1`](https://github.com/realgrando/tyler/tree/mark-1) | **Obsidian AI-First em Markdown** — Kernel com Lazy-Loading (`SKILL.md`), perfil cognitivo customizável, SOPs `00–03`, memória em 3 camadas `.md` e 3 sub-agentes isolados (`code-engineer`, `vault-librarian`, `vault-miner`). *(Com demos em GIF)* |
| **MARK II** | `28/10/2026` | [`mark-2`](https://github.com/realgrando/tyler/tree/mark-2) | **SQLite WAL & Schema de Realidade** — Schema rigoroso com 80+ variáveis em 7 domínios, Indexador Profundo do Vault em SQLite e Auditor Zero-Chute. |
| **MARK III** | `28/10/2026` | [`mark-3`](https://github.com/realgrando/tyler/tree/mark-3) | **Biometeorologia Automática** — Coleta diária via Open-Meteo (clima, temperatura, umidade, delta barométrico, AQI e luz solar) injetada no frontmatter. |
| **MARK IV** | `30/10/2026` | [`mark-4`](https://github.com/realgrando/tyler/tree/mark-4) | **Motor de BI no Terminal** — Correlações estatísticas de Pearson (`T0`, `Lag-1`, `Lag-2`), janela causal de 72h, projeção de 48h e gráficos ASCII. |
| **MARK V** | `06/11/2026` | [`mark-5`](https://github.com/realgrando/tyler/tree/mark-5) | **Sensor Térmico & Termodinâmica do Cofre** — Motor cinético que mede temperatura real de projetos, metas e estudos via `inertia_ttl` e detecta estagnação. |
| **MARK VI** | `08/11/2026` | [`mark-6`](https://github.com/realgrando/tyler/tree/mark-6) | **Cognição Cronológica & Bundles** — Síntese multi-ano a partir do SQLite, compilação de pacotes temáticos (base para RAG) e limpeza semântica de tags. |
| **MARK VII** | `02/11/2026` | [`mark-7`](https://github.com/realgrando/tyler/tree/mark-7) | **Braços no Google Workspace** — CLIs locais via OAuth 2.0 integrando Google Calendar, Tasks, Gmail e Drive direto no terminal. |
| **MARK VIII** | `12/11/2026` | [`mark-8`](https://github.com/realgrando/tyler/tree/mark-8) | **Integração Neural com Anki** — Criação de flashcards via AnkiConnect e guardião determinístico consultando o SQLite local de revisões. |
| **MARK IX** | `29/10/2026` | [`mark-9`](https://github.com/realgrando/tyler/tree/mark-9) | **Voz Offline no Linux** — Captura via PipeWire (`memo`) e transcrição 100% local em português via `whisper.cpp` (`ouvir`), sem nuvem. |
| **MARK X** | `21/11/2026` | [`mark-10`](https://github.com/realgrando/tyler/tree/mark-10) | **Kernel Determinístico Unificado (`tyler-core`)** — Todo o ecossistema compilado em uma CLI Python única (`boot`, `ingest`, `shutdown`, `debrief`, `note validate`) marcando a virada para desacoplar o Tyler do Obsidian. |

---

## Como Navegar ou Clonar uma Versão

Escolha o estágio exato que quer estudar ou rodar localmente:

```bash
# Exemplo: começar pelo núcleo puro em Markdown (MARK I)
git clone -b mark-1 https://github.com/realgrando/tyler.git

# Exemplo: ir direto para o Kernel determinístico unificado (MARK X)
git clone -b mark-10 https://github.com/realgrando/tyler.git
```

Cada branch contém seu próprio `README.md` técnico explicando o que mudou, quais arquivos entraram e como rodar localmente.
