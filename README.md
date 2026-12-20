# T.Y.L.E.R — MARK V

> Sensor térmico e motor cinético medindo a temperatura real de projetos, metas e estudos no Vault.

`branch: mark-5` · `06/11/2026` · [main](https://github.com/realgrando/tyler) · [← mark-4](https://github.com/realgrando/tyler/tree/mark-4) · **mark-5** · [mark-6 →](https://github.com/realgrando/tyler/tree/mark-6) · [MIT](LICENSE)

---

## O que mudou (MARK V)

Consegui, resolvi o problema do gelo. Um defeito clássico de qualquer sistema de metas e projetos é o **cemitério silencioso**: dezenas de notas marcadas como `in_progress` que na prática ninguém encosta há duas semanas. No **MARK V** implementei a **termodinâmica do cofre** — um motor cinético que calcula o decaimento térmico de cada entidade ativa com base no seu `inertia_ttl` (tempo máximo tolerado sem avanço real) e avisa automaticamente quando um projeto, estudo ou meta começou a esfriar ou congelar.

---

## O que entra nesta versão

```mermaid
flowchart LR
    ENT["Metas · Projetos · Livros · Estudos"] --> KE["vault_kinetic_engine.py"]
    KE --> SCORE["Cálculo Térmico (inertia_ttl + PoW)"]
    SCORE --> BRIDGE["core/kinetic_bridge.py"]
    BRIDGE --> ALERT["Alertas de Deriva · Auto-Wake · Rebalanceamento"]
    SOP["sop_04_inertia_sensor.md"] --> ALERT
```

- **Motor Cinético (`scripts/vault_kinetic_engine.py`):** executa varredura (`--tick`) sobre todas as entidades rastreadas (`classGoal`, `classProject`, `classVenture`, `classBook`, `classCourse`, `classSubject`), calcula dias sem Proof-of-Work real e classifica o estado térmico em relação ao `inertia_ttl` de cada frente.
- **Ponte Cinética (`core/kinetic_bridge.py`):** expõe diagnóstico estruturado de projetos aquecidos, esfriando e congelados, além de suporte a **Auto-Wake** (reativar automaticamente uma frente no momento em que há progresso real registrado).
- **Protocolo de Inércia (`agent-skill/sops/sop_04_inertia_sensor.md`):** define regras de governança para cobrança objetiva — diferenciando manutenção leve de avanço real em projetos e estudos.

---

## Setup Local

```bash
git clone -b mark-5 https://github.com/realgrando/tyler.git
export TYLER_VAULT_PATH="$HOME/Documents/Obsidian Vault"
python3 scripts/vault_kinetic_engine.py --tick
```

---

## Próximos Passos

Com o sistema já medindo dados diários, clima, correlações estatísticas e a temperatura viva de cada projeto, surge o desafio seguinte: como dar ao agente **visão histórica de anos inteiros** (milhares de notas) sem estourar a janela de contexto? No **MARK VI** entra a camada de **cognição cronológica, compilação de bundles temporais e higiene semântica de tags** — preparando a estrutura para memória de longo prazo e futuro RAG.
