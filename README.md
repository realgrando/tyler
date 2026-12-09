# T.Y.L.E.R — MARK VII

> Integração direta com Google Workspace pelo terminal: Calendar, Tasks, Gmail e Drive via OAuth local.

`branch: mark-7` · `02/11/2026` · [main](https://github.com/realgrando/tyler) · [← mark-6](https://github.com/realgrando/tyler/tree/mark-6) · **mark-7** · [mark-8 →](https://github.com/realgrando/tyler/tree/mark-8) · [MIT](LICENSE)

---

## O que mudou (MARK VII)

Por mais organizado que fosse o Obsidian, minha vida operacional real ainda dependia de abrir abas do navegador para checar compromissos, criar lembretes, responder e-mails ou buscar arquivos no Drive. No **MARK VII** o Tyler ganhou braços externos sobre o **Google Workspace**: quatro CLIs próprias autenticadas localmente via OAuth 2.0, permitindo que o agente cruze minha agenda real no boot matinal, crie tarefas em um segundo, consulte e-mails pendentes e manipule arquivos no Drive direto do chat.

---

## O que entra nesta versão

- **Google Calendar (`scripts/gcalendar.py`):** lista compromissos do dia/semana, cria e atualiza eventos com retorno em JSON limpo para cruzar no planejamento diário.
- **Google Tasks (`scripts/gtasks.py`):** cria, lista, conclui e limpa tarefas direto das listas do Google Tasks — ponte instantânea entre um dump rápido no chat e lembretes no celular.
- **Gmail (`scripts/gmail.py`):** busca threads, lê mensagens relevantes e auxilia na triagem sem abrir a caixa de entrada e perder foco.
- **Google Drive (`scripts/gdrive.py`):** lista, busca e sincroniza documentos na nuvem direto da linha de comando.

---

## Setup Local

```bash
git clone -b mark-7 https://github.com/realgrando/tyler.git
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
# Coloque seu credentials.json (OAuth Desktop App) em ~/.config/tyler/google/
python3 scripts/gcalendar.py auth
python3 scripts/gtasks.py list
```

---

## Próximos Passos

Com o mundo profissional e a agenda conectados ao terminal, o próximo ponto de atrito era a disciplina nos estudos de longo prazo: manter revisão espaçada viva todo dia sem deixar filas explodirem. No **MARK VIII** o Tyler se integra direto ao **Anki** com um guardião determinístico que monitora cards pendentes e trava o fechamento do dia se o estudo não foi feito.
