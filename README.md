<div align="center">

# T.Y.L.E.R — MARK I
### *A Gênese: transformando o Obsidian em um Segundo Cérebro AI-First*

[![Build](https://img.shields.io/badge/BUILD-MARK%20I-111111?style=for-the-badge&logo=github)](https://github.com/realgrando/tyler/tree/mark-1)
[![Core](https://img.shields.io/badge/CORE-Obsidian%20AI--First-7C3AED?style=for-the-badge&logo=obsidian&logoColor=white)](#arquitetura-do-mark-i)
[![Skill](https://img.shields.io/badge/KERNEL-Modular%20Markdown%20Skill-F97316?style=for-the-badge)](#como-funciona-por-baixo-do-capô)
[![License](https://img.shields.io/badge/LICENSE-MIT-2563EB?style=for-the-badge)](LICENSE)

**Linha do Tempo dos MARKs:**
[**`main` (Índice)**](https://github.com/realgrando/tyler) · **`► mark-1 (Você está aqui)`** · *`mark-2` (Em breve)*

</div>

---

## ⚡ A Origem (Por que o MARK I nasceu)

Eu sempre usei o Obsidian como meu Segundo Cérebro — estudos, projetos, metas, diários, livros, reflexões. Só que quem usa o Obsidian a sério descobre rápido o mesmo gargalo: **manter um cofre estruturado na mão dá trabalho demais**. Criar cada nota na pasta certa, preencher propriedades YAML, manter links, revisar a semana, escrever diário… quando a rotina aperta, o Segundo Cérebro vira um cemitério bonito de arquivos parados.

O **Tyler MARK I** nasceu de uma virada simples de chave: **em vez de eu operar o Obsidian na mão, por que não estruturar o Obsidian inteiro para ser AI-First e construir um agente capaz de operar o meu Vault de ponta a ponta?**

Esta branch guarda a **primeira build real** desse projeto — o núcleo puro em Markdown + estrutura AI-First do Obsidian que transformou minhas notas em um ambiente vivo operado por IA, onde eu converso naturalmente no terminal sobre o meu dia, meus projetos e meus estudos e o agente cuida de tudo diretamente no sistema de arquivos.

---

## 🎬 O MARK I na Prática

### 1. Terminal + Obsidian ao vivo (operação autônoma no dia a dia)
> *Terminal de um lado, Obsidian do outro: um comando natural no chat e o Tyler cria, edita e sincroniza notas no Vault em tempo real.*

<p align="center">
  <img src="assets/mark-1/demo-live-terminal-obsidian.gif" alt="Tyler MARK I alterando o Obsidian ao vivo pelo terminal" width="92%" />
</p>

### 2. A Estrutura do Obsidian AI-First
> *Topologia Hub-and-Spoke dividida em Pessoal, Profissional, Study e Configs — feita para ser lida e operada sem atrito pela IA.*

<p align="center">
  <img src="assets/mark-1/vault-structure.png" alt="Estrutura de pastas e classes do Obsidian AI-First" width="88%" />
</p>

### 3. Tour pelo Vault por dentro
> *Como o Obsidian funciona na prática: Daily dinâmica em DataviewJS, metas em cascata, classes tipadas e Grafo vivo.*

<p align="center">
  <img src="assets/mark-1/demo-obsidian-tour.gif" alt="Tour mostrando o funcionamento do Obsidian AI-First" width="92%" />
</p>

---

## 🧠 Como Funciona por Baixo do Capô (Arquitetura do MARK I)

O MARK I não é um prompt gigante jogado num chat. Ele foi arquitetado como um **Kernel modular em Markdown** conectado a um **Obsidian Vault estruturado para leitura e escrita autônoma por agentes**:

```mermaid
flowchart LR
    U["🧑 Você (Texto / Áudio / Comandos)"] --> K["⚙️ SKILL.md (Kernel MARK I)"]
    K --> P["🧬 Perfil Cognitivo (100% Customizável)"]
    K --> L["📂 Lazy-Load SOPs (00 a 03)"]
    K --> M["💾 Memória em 3 Camadas (Hot / Stream / Cold)"]
    K --> S["🤖 Auto-Spawn de Sub-Agentes"]
    L --> V["📓 Obsidian Vault AI-First (17 Classes · 20 Templates)"]
    S --> V
    S --> C["💻 Repositórios de Código"]
```

### 1. Kernel com Lazy-Loading e Orçamento de Contexto (`SKILL.md` + `sops/`)
Em vez de injetar dezenas de páginas de regras em toda conversa (queimando tokens e derrubando a precisão), o Kernel segue um pipeline fixo de **4 estágios por turno** (`Input Parsing ➔ Lazy-Load ➔ Execução/Auto-Spawn ➔ Teardown`) com teto rígido de tamanho por arquivo (`~6 KB` no Kernel, `~6 KB` na Memória Quente e até `~15 KB` por SOP). A cada mensagem, o agente identifica a intenção e lê **exclusivamente** o SOP do domínio acionado antes de agir.

### 2. Personalidade, Voz & Mimetismo 100% Customizáveis (`cognitive_profile_template.md`)
A identidade do agente não é travada em código — ela vive em um arquivo Markdown aberto que você molda exatamente para o seu perfil:
- **Tom e humor totalmente configuráveis:** você abre o arquivo e escolhe como o agente fala com você — pode deixá-lo com o humor seco e ácido do Jarvis, mais direto e provocador, mais analítico ou mais minimalista — definindo apelidos, nível de formalidade e como ele deve reagir quando notar padrões seus de fuga ou procrastinação.
- **Contexto real de vida:** você mapeia sua rotina, projetos ativos, relacionamentos-chave, ambiente ideal de foco e armadilhas mentais para que o agente entenda a sua realidade em vez de responder de forma genérica.
- **Mimetismo Cognitivo:** o agente adapta o estilo de escrita conforme o arquivo destino — redige diários e reflexões em **primeira pessoa fluida e autêntica** e vira a chave para postura cirúrgica de **Arquiteto de Software Sênior** em documentos técnicos e código.
- **Princípio da Não-Cristalização:** notas antigas do Vault são interpretadas como registros históricos superados, nunca como rótulos estáticos sobre o seu momento atual.

### 3. Operação Autônoma no Obsidian AI-First (`sop_03_vault_crud.md` + `vault-template/`)
O agente lê, cria, classifica e edita qualquer nota diretamente no sistema de arquivos sem trabalho manual seu:
- **Few-Shot Mirroring:** antes de criar uma nota nova em qualquer pasta, o agente lê 1 ou 2 notas irmãs recentes naquele diretório para replicar com exatidão a nomenclatura, o YAML, os wikilinks e o rodapé relacional.
- **Ontologia Tipada no Obsidian:** `17` classes OOP via **Metadata Menu** derivadas de `classBase` e `classTracked` (`classDaily`, `classGoal`, `classMetric`, `classBook`, `classCourse`, `classSubject`, `classPro`, `classVenture`, `classThought`, `classHub`, etc.), `20` templates com painéis **DataviewJS** e gerador automático da árvore temporal (`createNotesSystem.js`).
- **Protocolos especializados integrados:** criação de cursos e aulas (com sugestões automáticas de flashcards), biblioteca de livros com progresso, artefatos profissionais vinculados a Ventures, metas em cascata (`Weekly ➔ Monthly ➔ Annual`), métricas quantitativas e modo *Sparring Partner* socrático para decisões estratégicas.

### 4. Rituais Diários, Dump-to-Vault & Memória em 3 Camadas (`sop_01`, `sop_02`, `state/`)
- **Inicialização Matinal (*"Bom dia"*):** cruza agenda, ciclo ativo e metas semanais para entregar um briefing direto definindo a prioridade nuclear do dia e separando recalibragens legítimas de rota de distrações disfarçadas.
- **Dump-to-Vault (Descompressão Unificada):** você despeja um áudio transcrito ou texto corrido misturando múltiplos temas e o agente fatia tudo em um único turno — atualiza os dados do dia no YAML da Daily, funde reflexões na narrativa do diário, encaminha tarefas soltas e cria notas estruturadas para ideias novas.
- **Fechamento Noturno & Revisões Periódicas:** audita o dia com regra anti-inflação nas escalas (`0–5`), compila a linha do tempo cronológica na Daily e executa fechamentos/aberturas semanais e mensais com rotação de memória.
- **Memória Persistente em 3 Camadas (`state/`):**
  - `memory_hot_palace.md` — *Save game* ativo dos últimos 7 dias, ciclo vigente e prioridades (`~6 KB`).
  - `today_stream.md` — *Gravador de voo* (Event Bus append-only) registrando cada evento do dia com timestamp.
  - `memory_cold_archive.md` — *Arquivo frio* particionado por ano para onde cada semana encerrada é rotacionada sem inflar o contexto diário.

### 5. Auto-Ajuste & Meta-Governança (`sop_00_meta_governance.md`)
A arquitetura foi construída para **se ajustar e evoluir com o uso real**:
- **Detector Proativo de Evolução:** quando surge um padrão recorrente ainda não documentado, o agente executa por primeiros princípios e propõe formalizá-lo na arquitetura.
- **Matriz de Impacto Cruzado:** toda alteração estrutural (ex: criar um campo na Daily ou uma nova classe) atualiza em transação única todos os arquivos acoplados (template, classe, schema e SOP), impedindo dessincronização — sempre com snapshot Git antes de editar.

### 6. Tríade de Sub-Agentes Isolados (`subagents/`)
Para operações pesadas não sobrecarregarem o contexto principal, o Kernel faz auto-spawn de sub-agentes dedicados:
- **`code-engineer`** *(alto raciocínio · leitura/escrita)* — atua direto nos repositórios de código no terminal seguindo Clean Architecture, DDD, tipagem estrita e validação real de build/testes.
- **`vault-librarian`** *(modelo rápido · leitura/escrita)* — roda o **Root Cleaner cognitivo** (lê o conteúdo real das notas soltas na raiz sem regex cego) e triagem em lote das Inboxes preservando 100% do conteúdo e datas originais.
- **`vault-miner`** *(modelo leve · 100% read-only)* — varre dezenas de notas e diários antigos para cruzar contexto, extrair citações literais e mapear evolução cronológica devolvendo apenas um dossiê enxuto.

---

## 📁 Estrutura da Build (`mark-1`)

```text
tyler/ (branch: mark-1)
├── README.md                                 # Documentação técnica e diário do MARK I
├── SETUP_GUIDE.md                            # Guia completo passo a passo
├── assets/mark-1/                            # GIFs e prints da build MARK I
├── agent-skill/                              # O Kernel Cognitivo do Agente
│   ├── SKILL.md                              # Pipeline por turno, Lazy-Load e invariantes
│   ├── resources/
│   │   ├── cognitive_profile_template.md     # Identidade, tom, humor e mimetismo (100% editável)
│   │   ├── daily_yaml_schema.md              # Dicionário de dados da Daily
│   │   └── vault_schema_map.md               # Topologia de pastas, 17 classes e 20 templates
│   ├── sops/
│   │   ├── sop_00_meta_governance.md         # Auto-ajuste, orçamento de contexto e Matriz de Impacto
│   │   ├── sop_01_daily_rituals.md           # Bom dia, Dump-to-Vault e Fechamento Noturno
│   │   ├── sop_02_periodic_reviews.md        # Fechamento/Abertura semanal, mensal e rotação Hot -> Cold
│   │   └── sop_03_vault_crud.md              # CRUD autônomo no Vault, Few-Shot Mirroring e Sparring
│   ├── state/
│   │   ├── memory_hot_palace.template.md     # Save game ativo (curto prazo)
│   │   ├── today_stream.template.md          # Gravador de voo diário (Event Bus)
│   │   └── memory_cold_archive.template.md   # Arquivo frio histórico (longo prazo)
│   └── subagents/
│       ├── code_engineer.md                  # Engenharia de software isolada (Clean Arch / DDD)
│       ├── vault_librarian.md                # Root Cleaner cognitivo e triagem de Inboxes
│       └── vault_miner.md                    # Mineração semântica e busca histórica read-only
└── vault-template/                           # Estrutura completa de Obsidian AI-First
    ├── Central/Configs/Templates/            # 20 templates + 17 classes Metadata Menu + scripts
    ├── Central/Pessoal/                      # Journal, Cycles, Targets Base, Thoughts
    ├── Central/Profissional/                 # Ventures, Projetos e Documentos
    ├── Central/Study/                        # Subjects, Cursos, Livros e Notas
    └── .obsidian/                            # Plugins pré-configurados (Dataview, Templater, Metadata Menu)
```

---

## 📝 Diário do Fundador — Visão no MARK I

> Desde criança, por causa do Homem de Ferro, eu sempre tive na cabeça a vontade de ter um **Jarvis de fato** — algo realmente meu, construído para mim, moldado ao jeito como a minha mente funciona. Durante anos isso parecia só ficção; agora, pela primeira vez, eu finalmente tenho as ferramentas e o poder técnico nas mãos para tirar essa ideia do papel de verdade.
>
> O **MARK I** é o primeiro tijolo concreto dessa jornada: provar no uso diário que um agente consegue viver dentro da estrutura do meu Obsidian, entender o meu contexto, manter tudo organizado sozinho e evoluir comigo.
>
> E construindo essa base na mão — editando arquivo Markdown, configurando perfil cognitivo, escrevendo SOP por SOP — já começa a nascer um pensamento forte aqui: no futuro, dá perfeitamente para padronizar cada bloco desse sistema em um **site ou aplicativo**, onde qualquer pessoa consiga montar e personalizar o próprio agente visualmente, escrevendo poucas linhas ou escolhendo templates em vez de mexer em arquivo na mão. Mas por enquanto o laboratório é aqui, no código cru, validando cada engrenagem na vida real antes de escalar.

---

## 🧭 A Estrela Norte (*The North Star*)
*(Seção fixa e evolutiva presente em todos os MARKs)*

O destino final do **T.Y.L.E.R** é se tornar um **Jarvis real**: um sistema pessoal vivo, contínuo e verdadeiramente inteligente, operando ao meu lado em todas as áreas da vida.

Dentro dessa visão, **o Obsidian não é o quebra-cabeça inteiro — ele é apenas a primeira peça** (a camada inicial de interface e conhecimento em texto). Cada novo módulo que vai nascer nos próximos MARKs — banco de dados indexador, motor de BI e análise comportamental, sensores de inércia e rotina, **RAG profundo** sobre toda a minha história, memória de longo prazo e novas interfaces — está sendo pensado para ir se **desacoplando gradualmente** até formar um ecossistema maior, capaz de usar o Obsidian como uma de suas camadas ou operar de forma totalmente independente.

---

## 🚀 Como Rodar o MARK I Localmente

1. **Clone a branch `mark-1`:**
   ```bash
   git clone -b mark-1 https://github.com/realgrando/tyler.git
   ```
2. **Prepare o Vault AI-First:** copie `vault-template/` para o seu cofre do Obsidian e ative **Dataview**, **Templater** e **Metadata Menu** seguindo o [SETUP_GUIDE.md](SETUP_GUIDE.md).
3. **Instale a Skill & molde a personalidade:** copie `agent-skill/` para o diretório de skills do seu agente (Antigravity CLI, Claude Code, etc.), abra `resources/cognitive_profile_template.md`, configure quem você é e o tom/humor que quer no agente — e mande o seu primeiro *"Bom dia"*.

---

## 🛡️ Licença
Distribuído sob a licença **MIT**. Sinta-se livre para estudar, customizar e construir a sua própria versão.
