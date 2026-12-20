# T.Y.L.E.R — MARK II

> Banco de dados local (SQLite WAL), Schema de Realidade com 80+ variáveis, Indexador Profundo e Auditoria Zero-Chute.

`branch: mark-2` · `28/10/2026` · [main](https://github.com/realgrando/tyler) · [← mark-1](https://github.com/realgrando/tyler/tree/mark-1) · **mark-2** · [mark-3 →](https://github.com/realgrando/tyler/tree/mark-3) · [MIT](LICENSE)

---

## O que mudou (MARK II)

Já descobriu como resolver o problema do gelo? ... Definitivamente estou em hiperfoco e não durmo mais, tudo que eu sei fazer é pensar e desenvolver o Tyler.

Utilizei o **MARK I** rodando de verdade durante uma semana e logo bati no primeiro gargalo real de escala: fazer o Obsidian de banco de dados não é nada performático. Ler centenas de notas soltas em Markdown toda vez que eu precisava cruzar semanas ou meses queimava contexto demais, e o schema simples da minha Daily capturava muito pouco da minha realidade. Nessa versão, alocamos um **indexador profundo e uma camada de memória em SQLite WAL** para transformar o cofre inteiro em uma base consultável em milissegundos.

Junto com isso, redesenhamos do zero a forma de medir meus dias. Definimos **7 domínios estruturados** no frontmatter — `env_` (dados ambientais, ex: clima), `bio_` (dados biológicos, ex: sono), `exec_` (dados de execução, ex: foco), `poly_` (dados de estudo, ex: leitura), `cog_` (dados cognitivos, ex: clareza mental), `h_` / `bh_` (hábitos e comportamentos, ex: rotina) e `ctx_` (dados de contexto, ex: projetos) — chegando a **mais de 80 variáveis** que coleto todo dia, sem chute otimista. A partir daqui o Tyler deixa de só organizar notas e ganha o poder real da **telemetria**, preparando o terreno para cruzar minha vida inteira e extrair padrões que a olho nu passam batido.

Estou motivado demais e vendo muito futuro nisso. O que estamos construindo aqui é definitivamente apenas um teste e só o começo — o potencial é enorme, e a cada versão um horizonte novo se abre pra mim.

---

## O que entra nesta versão

```mermaid
flowchart LR
    V["Obsidian Vault (3.000+ .md)"] --> IDX["vault_deep_indexer.py"]
    IDX --> GDB[("vault_deep_graph.sqlite")]
    V --> AUD["telemetry_auditor.py"]
    S["daily_yaml_schema.md (80+ campos)"] --> AUD
    S --> SL["core/schema_loader.py"]
    A["Tyler Agent"] --> DB["core/db.py (SQLite WAL)"]
    DB --> MDB[("tyler_memory.db")]
```

- **Schema de Realidade (`agent-skill/resources/daily_yaml_schema.md`):** evoluiu do esqueleto inicial para **80+ campos estruturados em 7 domínios** (`env_`, `bio_`, `exec_`, `poly_`, `cog_`, `h_/bh_`, `ctx_`), governados pela **Lei da Humildade Epistêmica** em 3 camadas — ausência de queixa vira `null`, nunca chute otimista, e escalas `0–5` seguem calibração sóbria anti-inflação.
- **Indexador Profundo (`scripts/vault_deep_indexer.py`):** varre todas as notas do Vault, extrai frontmatter YAML, tags, categorias, contagem de palavras e datas, gravando um índice SQLite local consultável em milissegundos.
- **Memória Transacional SQLite WAL (`core/db.py` + `core/config.py`):** camada de persistência transacional para eventos do dia, handovers pendentes e estado operacional, reduzindo dependência de leitura linear de logs em texto.
- **Auditor de Telemetria & Schema Loader (`scripts/telemetry_auditor.py` + `core/schema_loader.py`):** carrega definições diretamente dos templates do Obsidian, audita lacunas nos registros diários e gera relatórios objetivos de integridade.

---

## Setup Local

```bash
git clone -b mark-2 https://github.com/realgrando/tyler.git
export TYLER_VAULT_PATH="$HOME/Documents/Obsidian Vault"
python3 scripts/vault_deep_indexer.py
python3 scripts/telemetry_auditor.py --days 7
```

---

## Próximos Passos

Com o banco SQLite rodando e o schema de 80+ variáveis capturando a realidade de forma limpa, o próximo passo óbvio é parar de depender de preenchimento manual para variáveis exógenas que o computador já consegue buscar sozinho — começando pela coleta automática de clima, pressão atmosférica, umidade e luz solar via API no **MARK III**, antes de ligar o motor estatístico em cima dessa base inteira.
