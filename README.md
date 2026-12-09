# T.Y.L.E.R — MARK I

> Agente de IA pessoal para operar rotina, projetos, estudos e conhecimento no dia a dia.

`branch: mark-1` · [main](https://github.com/realgrando/tyler) · **mark-1** · [MIT](LICENSE)

---

## A Ideia

Sou um viciado em organização. Usei por anos sistemas complexos no Notion que cobriam minha vida de ponta a ponta — fui evoluindo e entendendo que sistemas complexos não geram eficácia, apenas ruído e falsa organização e produtividade.

Até que, como um bom viciado, não parei por aí e continuei: migrei para o Obsidian e centralizei literalmente tudo lá: estudos, rotina, projetos profissionais, notas pessoais, escritos do dia e pensamentos soltos só para tirar coisas da mente. Notas simples, onde eu só precisava escrever e conectar uma nota na outra — até eu me tornar um ótimo escritor (a escrita me salvou, tente você também), passar de **3.000 notas** e montar um grafo alienígena. Nesse meio tempo fui construindo um sistema completo, dessa vez focado em eficácia, para centralizar minha vida ali.

Uso o Obsidian como meu Segundo Cérebro há alguns anos, totalmente manual, com alguns plugins e facilitadores — mas nada perto da virada completa na mesa que a IA causou. Fui bem cauteloso para decidir finalmente usar IA da forma certa, botando pra fazer o trabalho sujo e burocrático pra mim.

Então, assistindo Iron Man percebi que eu e o Tony temos muito em comum (somos ótimos vibe coders), decidi que queria ter um assistente como o Jarvis. Claro que não teremos um Jarvis tão cedo nesse mundo, mas a IA já podia me ajudar a organizar notas, escrever resumos, analisar alguns dados e — o melhor de tudo — **automatizar todo o processo manual diário** que eu tinha com metas, criação de templates e manutenção no meu Vault. Foi aí que nasceu o **Tyler** *(não é o Durden)*, minha belezinha que faz tudo por mim e me economiza umas **2h por dia** no pior dos cenários.

No **MARK I**, o foco é exatamente essa base: uma **Skill modular em Markdown** plugada em um **Obsidian AI-First**, dando ao agente controle real para operar o cofre inteiro direto no sistema de arquivos.

---

## Na Prática

### Terminal + Obsidian ao vivo
*Terminal aberto de um lado, Obsidian do outro — comando natural no chat, nota criada ou atualizada no Vault em tempo real.*

![Tyler MARK I operando o Obsidian ao vivo pelo terminal](assets/mark-1/demo-live-terminal-obsidian.gif)

### Estrutura do Obsidian AI-First
*Árvore de diretórios e classes tipadas pensadas para leitura e escrita autônoma pelo agente.*

![Estrutura do Obsidian AI-First](assets/mark-1/vault-structure.png)

### Tour pelo Vault
*Daily dinâmica em DataviewJS, metas em cascata, templates e grafo vivo.*

![Tour pelo funcionamento do Obsidian](assets/mark-1/demo-obsidian-tour.gif)

---

## Arquitetura (MARK I)

O MARK I foi desenhado como um **Kernel modular em Markdown** conectado diretamente ao sistema de arquivos do Obsidian — sem depender de automação de interface gráfica:

```mermaid
flowchart LR
    U["Você (Texto / Áudio)"] --> K["SKILL.md (Kernel MARK I)"]
    K --> P["Perfil Cognitivo (Editável)"]
    K --> L["Lazy-Load SOPs (00–03)"]
    K --> M["Memória em 3 Camadas"]
    K --> S["Sub-Agentes Isolados"]
    L --> V["Obsidian Vault AI-First"]
    S --> V
    S --> C["Repositórios de Código"]
```

### 1. Kernel com Lazy-Loading (`SKILL.md` + `sops/`)
Cada turno segue um pipeline de 4 estágios (`Input Parsing -> Lazy-Load -> Execução/Auto-Spawn -> Teardown`) com orçamento rígido de contexto (`~6 KB` no Kernel, `~6 KB` na Memória Quente, até `~15 KB` por SOP). O agente nunca carrega todos os manuais de uma vez: identifica a intenção e lê apenas o SOP do domínio acionado.

### 2. Identidade & Personalidade Customizáveis (`cognitive_profile_template.md`)
Nada no comportamento do agente é engessado. Todo o perfil vive em um arquivo Markdown que você abre e molda como quiser:
- **Tom e humor configuráveis:** pode deixar com o humor seco e ácido do Jarvis, mais direto, mais analítico ou totalmente minimalista — definindo forma de tratamento e como o agente deve agir diante de procrastinação ou fugas.
- **Contexto real:** rotina, projetos ativos, pessoas próximas, sensibilidades e padrões comportamentais mapeados para respostas contextualizadas.
- **Mimetismo cognitivo:** escreve em primeira pessoa fluida nas notas de diário/reflexão e alterna automaticamente para tom seco de engenheiro sênior em documentos técnicos e código.
- **Princípio da Não-Cristalização:** notas antigas são tratadas como histórico superado, nunca como rótulos fixos do presente.

### 3. Operação Autônoma no Obsidian (`sop_03_vault_crud.md` + `vault-template/`)
- **Few-Shot Mirroring:** antes de criar qualquer nota, o agente lê 1 ou 2 notas irmãs na pasta destino para clonar nomenclatura, frontmatter YAML, wikilinks e rodapé relacional.
- **Ontologia tipada:** `17` classes OOP via Metadata Menu (`classBase`, `classTracked`, `classDaily`, `classGoal`, `classMetric`, `classBook`, `classCourse`, `classSubject`, `classPro`, `classVenture`, `classThought`, `classHub`, etc.), `20` templates com DataviewJS e gerador automático da árvore temporal (`createNotesSystem.js`).
- **Fluxos prontos:** cursos e aulas (com sugestão de flashcards), biblioteca de livros, artefatos profissionais por Venture, metas em cascata (`Weekly -> Monthly -> Annual`), métricas quantitativas e modo *Sparring Partner* para decisões.

### 4. Rituais Diários, Dump-to-Vault & Memória em 3 Camadas (`sop_01`, `sop_02`, `state/`)
- **Rotina diária:** abertura matinal cruzando agenda, ciclo ativo e metas da semana; **Dump-to-Vault** fatiando áudios/textos multitemáticos em um único turno (dados no YAML da Daily, narrativa no diário, tarefas e novas notas); fechamento noturno calibrado (regra anti-inflação `0–5`) e revisões semanais/mensais.
- **Memória em Markdown (`state/`):**
  - `memory_hot_palace.md` — save game ativo dos últimos 7 dias (`~6 KB`).
  - `today_stream.md` — gravador de voo append-only com timestamp de cada evento do dia.
  - `memory_cold_archive.md` — arquivo histórico particionado por ano (rotação semanal `Hot -> Cold`).

### 5. Auto-Ajuste & Meta-Governança (`sop_00_meta_governance.md`)
O agente consegue evoluir a própria estrutura durante o uso:
- **Detector proativo:** identifica fluxos recorrentes ainda não formalizados e propõe transformá-los em SOP ou sub-agente.
- **Matriz de Impacto Cruzado:** alterações estruturais (como novos campos na Daily ou novas classes) atualizam em bloco todos os arquivos acoplados (template, classe, schema e SOP), sempre com snapshot Git prévio.

### 6. Sub-Agentes Isolados (`subagents/`)
Disparo automático em contextos isolados para tarefas pesadas não poluírem a sessão principal:
- `code-engineer` — implementação, refatoração Clean Arch/DDD, tipagem estrita e testes direto nos repositórios via terminal.
- `vault-librarian` — *Root Cleaner* cognitivo (classifica notas soltas lendo o conteúdo real, sem regex cego) e triagem em lote das Inboxes.
- `vault-miner` — pesquisa read-only em dezenas de notas/diários antigos retornando dossiê enxuto com citações e cronologia.

---

## Estrutura (`mark-1`)

```text
tyler/ (branch: mark-1)
├── README.md
├── SETUP_GUIDE.md
├── assets/mark-1/
├── agent-skill/
│   ├── SKILL.md
│   ├── resources/
│   │   ├── cognitive_profile_template.md
│   │   ├── daily_yaml_schema.md
│   │   └── vault_schema_map.md
│   ├── sops/
│   │   ├── sop_00_meta_governance.md
│   │   ├── sop_01_daily_rituals.md
│   │   ├── sop_02_periodic_reviews.md
│   │   └── sop_03_vault_crud.md
│   ├── state/
│   │   ├── memory_hot_palace.template.md
│   │   ├── today_stream.template.md
│   │   └── memory_cold_archive.template.md
│   └── subagents/
│       ├── code_engineer.md
│       ├── vault_librarian.md
│       └── vault_miner.md
└── vault-template/
    ├── Central/Configs/Templates/   # 20 templates · 17 classes Metadata Menu · scripts
    ├── Central/Pessoal/             # Journal · Cycles · Targets Base · Thoughts
    ├── Central/Profissional/        # Ventures · Projetos · Documentos
    ├── Central/Study/               # Subjects · Cursos · Livros · Notas
    └── .obsidian/                   # Dataview · Templater · Metadata Menu
```

---

## Diário do Fundador (MARK I)

> Sempre quis ter algo realmente meu, moldado ao jeito como minha mente funciona — e pela primeira vez tenho as ferramentas para construir isso de verdade.
>
> No MARK I tudo ainda é na mão mesmo: abrir arquivo Markdown, configurar o perfil cognitivo, ajustar SOP por SOP e conectar no Obsidian. Mas construindo peça por peça já fica forte a ideia de, no futuro, padronizar cada bloco dessa arquitetura em um site ou app onde qualquer pessoa consiga customizar o próprio agente visualmente, escrevendo poucas linhas ou escolhendo templates em vez de editar arquivo na mão. Por enquanto o laboratório é aqui, no código cru, validando no uso real.

---

## Visão de Longo Prazo (Norte)

*Seção fixa presente em todos os MARKs, evoluindo junto com o projeto.*

O norte final do **T.Y.L.E.R** é construir um **Jarvis de fato**: um sistema pessoal contínuo, inteligente e autônomo cobrindo rotina, engenharia, decisões e conhecimento.

O Obsidian não é o quebra-cabeça inteiro — é a primeira peça. Cada módulo dos próximos MARKs (banco de dados indexador, motor de BI e análise comportamental, sensor térmico, RAG profundo sobre todo o histórico, memória contínua e novas interfaces) nasce preparado para ir se desacoplando gradualmente, podendo operar com o Obsidian como uma das camadas ou de forma totalmente independente.

---

## Setup Local

```bash
git clone -b mark-1 https://github.com/realgrando/tyler.git
```

1. Copie `vault-template/` para o seu cofre do Obsidian e ative **Dataview**, **Templater** e **Metadata Menu** ([SETUP_GUIDE.md](SETUP_GUIDE.md)).
2. Copie `agent-skill/` para o diretório de skills do seu agente (Antigravity CLI, Claude Code, etc.).
3. Preencha `agent-skill/resources/cognitive_profile_template.md` com seu perfil, tom e regras — e mande o primeiro *"Bom dia"*.
