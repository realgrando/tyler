# T.Y.L.E.R — MARK IX

> Interface por voz 100% offline no Linux usando PipeWire e `whisper.cpp` local para alimentar o Tyler sem teclado.

`branch: mark-9` · `29/10/2026` · [main](https://github.com/realgrando/tyler) · [← mark-8](https://github.com/realgrando/tyler/tree/mark-8) · **mark-9** · [mark-10 →](https://github.com/realgrando/tyler/tree/mark-10) · [MIT](LICENSE)

---

## O que mudou (MARK IX)

Nos dias mais pesados, digitar um resumo completo de rotina, treino, reflexões e tarefas quebrava o ritmo — e mandar áudios pessoais para APIs pagas ou serviços de nuvem nunca foi uma opção que me agradava. No **MARK IX** o Tyler ganhou ouvidos **100% locais e offline no Linux**: aperto um comando (`memo`), falo tudo o que aconteceu em português natural, e o script `ouvir` normaliza o áudio via `ffmpeg` e transcreve localmente com `whisper.cpp`, jogando o texto pronto para o agente fatiar em dados YAML, diário, tarefas e notas.

---

## O que entra nesta versão

- **Gravador Rápido (`scripts/memo`):** captura áudio direto do microfone via `pw-record` (PipeWire), encerra com `[ENTER]` preservando o cabeçalho WAV limpo e mantém um symlink fixo para o último áudio gravado.
- **Transcritor Offline (`scripts/ouvir`):** converte o WAV para `16 kHz mono PCM` com `ffmpeg` e executa `whisper-cli` (`whisper.cpp` + modelo `ggml-base.bin` em português) rodando inteiramente na CPU local — latência baixa, custo zero e privacidade absoluta.

---

## Setup Local

```bash
git clone -b mark-9 https://github.com/realgrando/tyler.git
# Requisitos Linux: pipewire (pw-record), ffmpeg e whisper-cli + modelo ggml-base.bin
./scripts/memo
./scripts/ouvir
```

---

## Próximos Passos

Olhando para o repositório no **MARK IX**, já temos dezenas de scripts poderosos — banco SQLite, clima, BI, sensor térmico, cognição cronológica, Google Workspace, Anki e voz offline — mas tudo ainda espalhado em peças soltas. O próximo salto no **MARK X** é consolidar toda essa engrenagem em um **Kernel determinístico unificado (`tyler-core`)**, encerrando a fase de "scripts soltos em cima do Obsidian" e preparando o terreno para desacoplar o Tyler em algo muito maior.
