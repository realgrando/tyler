# T.Y.L.E.R — MARK VI

> Memória temporal de longo prazo: síntese cronológica do cofre, bundles temáticos para RAG e higiene semântica de tags.

`branch: mark-6` · `08/11/2026` · [main](https://github.com/realgrando/tyler) · [← mark-5](https://github.com/realgrando/tyler/tree/mark-5) · **mark-6** · [mark-7 →](https://github.com/realgrando/tyler/tree/mark-7) · [MIT](LICENSE)

---

## O que mudou (MARK VI)

Um Segundo Cérebro com anos de escrita e milhares de notas tem ouro enterrado no histórico, mas jogar tudo cru no prompt destrói atenção e contexto — e tags acumuladas sem padrão sujam o grafo. No **MARK VI** criei a camada de **cognição cronológica e higiene semântica**: scripts determinísticos que lêem o índice SQLite, compilam a evolução ano a ano em pacotes limpos e padronizam a taxonomia de tags, deixando toda a base estruturalmente pronta para buscas profundas e futuros pipelines de RAG.

---

## O que entra nesta versão

- **Síntese Cronológica (`scripts/vault_chronological_cognition.py`):** agrupa todas as notas indexadas por ano e domínio, mapeia volume de escrita, tags dominantes e notas mais densas, exportando `tyler_chronological_cognition.md` e `tyler_chronological_ledger.json`.
- **Compilador de Bundles (`scripts/generate_chronological_bundles.py`):** gera pacotes consolidados por período e área (`Archive`, semestres, `Personal_Thoughts`, `Engineering_and_Study`) ideais para revisões longas e ingestão vetorial futura.
- **Limpeza Semântica (`scripts/tag_cleaner.py`):** normaliza tags redundantes ou fora de padrão no frontmatter YAML em lote, mantendo o grafo limpo e consultável.

---

## Setup Local

```bash
git clone -b mark-6 https://github.com/realgrando/tyler.git
python3 scripts/vault_deep_indexer.py
python3 scripts/vault_chronological_cognition.py
python3 scripts/generate_chronological_bundles.py
```

---

## Próximos Passos

Até aqui o Tyler domina completamente tudo que vive *dentro* do Obsidian — rotina, dados, clima, BI, termodinâmica e história de anos. O próximo salto no **MARK VII** é romper a bolha do cofre e dar braços ao agente no mundo real: conectar direto na agenda, tarefas, e-mails e arquivos do **Google Workspace**.
