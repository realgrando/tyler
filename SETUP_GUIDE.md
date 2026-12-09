# GUIA COMPLETO DE CONFIGURAÇÃO (LIFE OS + OBSIDIAN + AGENT SKILL)

Este guia ensina, passo a passo, como montar do zero o seu **Segundo Cérebro no Obsidian** integrado a um **Agente de IA Pessoal (estilo Jarvis)**.

---

## ÍNDICE
1. [Visão Geral da Arquitetura](#1-visão-geral-da-arquitetura)
2. [Passo 1: Estruturando o seu Obsidian Vault](#passo-1-estruturando-o-seu-obsidian-vault)
3. [Passo 2: Instalando e Configurando os Plugins](#passo-2-instalando-e-configurando-os-plugins)
4. [Passo 3: Instalando a Skill do Agente](#passo-3-instalando-a-skill-do-agente)
5. [Passo 4: Personalizando o seu Perfil Cognitivo](#passo-4-personalizando-o-seu-perfil-cognitivo)
6. [Passo 5: Como Usar no Dia a Dia](#passo-5-como-usar-no-dia-a-dia)

---

## 1. VISÃO GERAL DA ARQUITETURA

O sistema combina dois componentes principais:
1. **Obsidian Vault (Hardware / Memória):** Uma estrutura de arquivos Markdown limpa, organizada no modelo *Hub-and-Spoke*, com templates relacionais em DataviewJS e classes tipadas via Metadata Menu.
2. **AI Agent Skill (Software / Inteligência):** Um agente autônomo em Markdown com personalidade 100% customizável, rituais diários ("Bom dia" / "Boa noite"), captura unificada de rotina e pensamentos (Dump-to-Vault), auto-evolução governada e sub-agentes isolados para tarefas pesadas.

---

## PASSO 1: ESTRUTURANDO O SEU OBSIDIAN VAULT

Você pode simplesmente copiar o conteúdo da pasta `vault-template/` deste repositório para o diretório do seu Obsidian Vault.

A estrutura de diretórios do cofre é dividida em **Central/**:
```text
Seu Vault/
└── Central/
    ├── Pessoal/            # Diários, Ciclos, Metas em cascata e Ensaios
    │   ├── 1. Inbox/       # Caixa de entrada para pensamentos soltos
    │   ├── Cycles/         # Ciclos de foco biológico e rotina (6-8 semanas)
    │   ├── Journal/        # Anos/Meses/Semanas/Dailies
    │   ├── Targets Base/   # Goals (Annual, Monthly, Weekly) e Metrics
    │   └── Thoughts/       # Reflexões e notas pessoais
    ├── Profissional/       # Empresas, projetos, reuniões e estratégias
    │   └── 1. Inbox/       # Caixa de entrada profissional
    ├── Study/              # Cursos, matérias e biblioteca de livros
    │   └── 1. Inbox/       # Caixa de entrada de estudos
    └── Configs/            # Infraestrutura de templates e classes
        └── Templates/
            ├── Class/      # 17 definições de classes do Metadata Menu
            ├── Scripts/    # Scripts do Templater (createNotesSystem.js)
            └── *.md        # Templates das notas (Daily, Book, Course, etc.)
```

---

## PASSO 2: INSTALANDO E CONFIGURANDO OS PLUGINS

Abra o Obsidian em **Settings -> Community Plugins** e instale os seguintes plugins essenciais:

1. **Dataview** (Obrigatório):
   - Ative: *Enable JavaScript Queries* e *Enable Inline JavaScript Queries*.
   - É o motor que renderiza as tabelas de metas, livros em andamento e o dashboard dinâmico da Daily.
2. **Templater** (Obrigatório):
   - Em *Template folder location*, selecione: `Central/Configs/Templates`.
   - Em *User System Command Functions*, você pode apontar scripts como `createNotesSystem.js`.
3. **Metadata Menu** (Obrigatório para classes tipadas):
   - Para facilitar, copie o arquivo pré-configurado `vault-template/.obsidian/plugins/metadata-menu/data.json` diretamente para a pasta do plugin no seu vault (`.obsidian/plugins/metadata-menu/data.json`).
   - Configurações-chave:
     - *Class files path:* `Central/Configs/Templates/Class/`
     - *Global file class:* `classBase`
     - *File class alias:* `Class`
     - *Enable Tab Header:* `true`
     - *Enable Properties:* `true`
     - *File class icon:* `package`
4. **Plugins Opcionais Recomendados:**
   - *Excalidraw*: Para desenhos e diagramas visuais.
   - *Iconic*: Para ícones elegantes nas pastas.

---

## PASSO 3: INSTALANDO A SKILL DO AGENTE

A pasta `agent-skill/` é compatível com o ecossistema de Skills de Agentes de IA (como **Google Antigravity**, **Claude Code**, **Cursor**, etc.):

1. Copie a pasta `agent-skill/` para a pasta de skills do seu ambiente:
   - No Antigravity: `~/.agents/skills/personal-os/` (ou `~/.gemini/antigravity-cli/skills/`)
   - Ou aponte a pasta no seu arquivo de configuração de regras.
2. Personalize o nome do agente em `agent-skill/SKILL.md` (no campo `name:`):
   - Pode chamar de `tyler`, `jarvis`, `aegis` ou o nome que preferir.

---

## PASSO 4: PERSONALIZANDO O SEU PERFIL COGNITIVO

Abra o arquivo `agent-skill/resources/cognitive_profile_template.md` e preencha com a sua realidade:
- **Identidade e Apelidos:** Como você quer ser chamado pelo agente.
- **Essência e Sensibilidades:** Como é o seu ambiente ideal de trabalho e seus limites de foco.
- **Armadilhas Mentais e Gatilhos:** Onde você costuma procrastinar e como o agente deve te dar o choque de realidade lúcido quando você se esquivar.
- **Projetos Ativos:** As ventures, estudos ou objetivos que realmente movem seu ponteiro no momento.
- **Voz do Agente:** Quando ele redigir diários em seu nome, usará a **primeira pessoa ("eu fiz", "percebi")** mimetizando seu tom de voz visceral.

---

## PASSO 5: COMO USAR NO DIA A DIA

### 1. Pela Manhã: O Comando "Bom dia"
Diga *"Bom dia"* para o agente. Ele executará o **SOP 01**:
- Inspeciona suas metas semanais ativas (`Targets Base/Goals/Weekly/`).
- Checa quantos dias faltam até o fim da semana.
- Avalia sua largada biológica (sono, energia) e entrega um briefing tático claro com choque de realidade sem enrolação.

### 2. Ao Longo do Dia: "Dump-to-Vault" (Despejo sem Burocracia)
Você não precisa ficar preenchendo formulários. Apenas converse com o agente:
- *"Acabei de treinar perna, foi pesado, nota 4. Tomei 2 expressos hoje."*
- *"Estava lendo o capítulo 2 de Clean Architecture e tive um insight sobre Use Cases..."*
- *"Tô sentindo um cansaço estranho pós-almoço e uma vontade de ficar no feed, me ajuda a voltar pro foco."*

O agente faz o **fatiamento automático**:
- Atualiza o frontmatter YAML da Daily de hoje.
- Integra o desabafo ou insight existencial na seção `**The Day:**` da nota diária na sua 1ª pessoa.
- Registra o evento no gravador de voo (`today_stream.md`).

### 3. À Noite: O Fechamento Noturno
Diga *"Boa noite"* ou *"Encerrando o dia"*:
- O agente audita o frontmatter da Daily.
- Aplica a Linha de Base Sóbria (Nota 3 como padrão; notas 4 ou 5 apenas com ênfase explícita).
- Compila o resumo cronológico do dia no final da nota diária.
- Deixa a lousa limpa para o dia seguinte.

### 4. No Domingo à Noite: Revisão Semanal
Diga *"Fechar semana"*:
- O agente audita os checkboxes das metas da semana (`Targets Base/Goals/Weekly/`).
- Gera a síntese da semana na nota `week-<ww>.md`.
- Executa a rotação de memória (Hot -> Cold), arquivando a semana e preparando a próxima.
