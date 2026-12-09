# T.Y.L.E.R — MARK VIII

> Integração direta com o Anki: criação de flashcards via terminal, métricas de retenção e guardião determinístico de estudo.

`branch: mark-8` · `12/11/2026` · [main](https://github.com/realgrando/tyler) · [← mark-7](https://github.com/realgrando/tyler/tree/mark-7) · **mark-8** · [mark-9 →](https://github.com/realgrando/tyler/tree/mark-9) · [MIT](LICENSE)

---

## O que mudou (MARK VIII)

Estudar sem revisão espaçada faz boa parte do conhecimento evaporar em semanas — mas abrir o Anki manualmente para criar cards depois de cada aula ou livro gera fricção, e em dias corridos a fila acumula fácil. No **MARK VIII** conectei o Tyler diretamente ao **Anki**: ele consegue transformar sínteses de notas em flashcards prontos via AnkiConnect e ainda roda um guardião local que lê o banco SQLite do Anki para conferir quantos cards foram revisados hoje e impedir que o dia feche em zero sem cobrança real.

---

## O que entra nesta versão

- **Anki CLI (`scripts/anki_tool.py`):** conversa com o plugin **AnkiConnect** (`localhost:8765`) para listar decks, consultar cards pendentes e injetar novos flashcards gerados a partir de aulas, livros e zettels do cofre.
- **Guardião Determinístico (`scripts/tyler-anki-guard`):** acessa o SQLite local do Anki em modo leitura segura (mesmo com o app aberto), contabiliza revisões feitas no dia e cards vencidos, funcionando como trava real de disciplina no fechamento noturno.

---

## Setup Local

```bash
git clone -b mark-8 https://github.com/realgrando/tyler.git
export TYLER_ANKI_DB="$HOME/.local/share/Anki2/User 1/collection.anki2"
python3 scripts/anki_tool.py decks
./scripts/tyler-anki-guard
```

---

## Próximos Passos

Com agenda, tarefas, Obsidian, BI e estudos operando no terminal, o último grande atrito de entrada de dados era o teclado: no fim de um dia cansativo, digitar tudo que aconteceu dá preguiça. No **MARK IX** entra **captura e transcrição de voz 100% offline no Linux** via `PipeWire + whisper.cpp`, permitindo descarregar o dia inteiro falando naturalmente.
