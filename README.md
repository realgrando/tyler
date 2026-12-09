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

![Tyler MARK I operando o Obsidian ao vivo pelo terminal](assets/mark-1/demo-terminal-obsidian.gif)

![Tour pelo Vault Obsidian AI-First](assets/mark-1/demo-obsidian-tour.gif)

---

## O Sistema (MARK I)

O MARK I é um **Kernel modular em Markdown** conectado diretamente ao sistema de arquivos do Obsidian — sem depender de automação de interface gráfica:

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

- **Kernel com Lazy-Loading (`SKILL.md` + `sops/00–03`):** cada turno executa `Input Parsing -> Lazy-Load -> Execução/Auto-Spawn -> Teardown` com orçamento rígido de contexto (`~6 KB` no Kernel, `~6 KB` na Memória Quente, até `~15 KB` por SOP). O agente identifica a intenção e carrega apenas o manual necessário.
- **Identidade e personalidade customizáveis (`resources/cognitive_profile_template.md`):** nada é engessado — você abre o arquivo Markdown e molda o tom e o humor (seco e ácido estilo Jarvis, direto, analítico ou minimalista), rotina, projetos ativos, regras contra procrastinação e **mimetismo cognitivo** (primeira pessoa em diários/reflexões e tom seco de engenheiro sênior em docs técnicos). Notas antigas seguem o *Princípio da Não-Cristalização* (histórico superado, nunca rótulo fixo).
- **Operação autônoma no Obsidian (`sop_03_vault_crud.md` + `vault-template/`):** aplica **Few-Shot Mirroring** (lê 1–2 notas irmãs na pasta destino antes de escrever para clonar YAML, nomenclatura, wikilinks e rodapé) sobre uma ontologia de **17 classes OOP** via Metadata Menu, **20 templates** com DataviewJS e gerador automático da árvore temporal (`createNotesSystem.js`) — cobrindo cursos/aulas, livros, filmes, projetos por Venture, metas em cascata (`Weekly -> Monthly -> Annual`), métricas quantitativas e modo *Sparring Partner*.
- **Rituais diários, Dump-to-Vault e memória em 3 camadas (`sop_01`, `sop_02`, `state/`):** abertura matinal cruzando agenda, ciclo e metas; **Dump-to-Vault** fatiando áudios/textos multitemáticos em um único turno (YAML da Daily, narrativa, tarefas e notas novas); fechamento noturno calibrado (`0–5`) e revisões semanais/mensais. Persistência 100% em Markdown: `memory_hot_palace.md` (últimos 7 dias), `today_stream.md` (log cronológico append-only do dia) e `memory_cold_archive.md` (arquivo anual via rotação `Hot -> Cold`).
- **Auto-ajuste e Meta-Governança (`sop_00_meta_governance.md`):** detecta fluxos recorrentes e propõe novos SOPs ou sub-agentes; qualquer mudança estrutural (novo campo na Daily ou nova classe) dispara a **Matriz de Impacto Cruzado**, atualizando template, classe, schema e SOP em bloco com snapshot Git prévio.
- **Sub-agentes isolados (`subagents/`):** disparados em sessões separadas para não poluir o contexto principal — `code-engineer` (implementação, Clean Arch/DDD e testes via terminal), `vault-librarian` (*Root Cleaner* cognitivo lendo conteúdo real + triagem de Inboxes) e `vault-miner` (pesquisa read-only em dezenas de notas antigas retornando dossiê enxuto com citações).

**Exemplos de uso no dia a dia:**
- **Abertura e fechamento do dia:** mando um *"Bom dia"* e ele cruza ciclo ativo, metas da semana e pendências; à noite fecha a Daily, atualiza métricas e consolida o resumo sem eu preencher campo por campo.
- **Dump-to-Vault (tudo misturado numa mensagem só):** jogo treino, ideia de projeto, trecho de livro e uma reflexão juntos — ele fatia tudo em um turno, grava os dados na Daily, cria as notas novas com `[[wikilinks]]` e mantém o YAML padronizado.
- **Faxina do cofre (`vault-librarian`):** lê notas soltas jogadas na raiz ou acumuladas nas Inboxes, entende o conteúdo real e move cada uma para a pasta e classe corretas.
- **Metas e revisões em cascata:** cria, atualiza e audita metas semanais, mensais e anuais, gera a consolidação do período e rotaciona a memória (`Hot -> Cold`).
- **Pesquisa, estudos e código:** cria notas de livros e aulas sugerindo flashcards, minera dezenas de notas antigas (`vault-miner`) retornando contexto pronto, atua como *Sparring Partner* em decisões e aciona o `code-engineer` direto nos repositórios quando a tarefa é programação.

**Impacto real na rotina:**
- **~2h por dia devolvidas:** o trabalho braçal de abrir templates, preencher frontmatter, conectar links, limpar pastas e revisar metas sumiu.
- **Fricção zero para capturar:** mesmo em dias corridos o Segundo Cérebro não atrasa — uma mensagem curta no terminal mantém tudo vivo e atualizado.
- **Menos manutenção, mais execução:** o Obsidian deixou de ser um sistema que exigia energia para ser mantido e voltou a trabalhar a meu favor, liberando cabeça para código, treino e estudo profundo.

<details>
<summary><strong>Estrutura de arquivos (mark-1)</strong></summary>

```text
tyler/ (branch: mark-1)
├── README.md
├── SETUP_GUIDE.md
├── assets/mark-1/
├── agent-skill/
│   ├── SKILL.md
│   ├── resources/      # cognitive_profile_template · daily_yaml_schema · vault_schema_map
│   ├── sops/           # sop_00_meta_governance · sop_01_daily · sop_02_reviews · sop_03_crud
│   ├── state/          # memory_hot_palace · today_stream · memory_cold_archive (templates)
│   └── subagents/      # code_engineer · vault_librarian · vault_miner
└── vault-template/
    ├── Central/Configs/Templates/   # 20 templates · 17 classes Metadata Menu · scripts
    ├── Central/Pessoal/             # Journal · Cycles · Targets Base · Thoughts
    ├── Central/Profissional/        # Ventures · Projetos · Documentos
    ├── Central/Study/               # Subjects · Cursos · Livros · Notas
    └── .obsidian/                   # Dataview · Templater · Metadata Menu
```

</details>

---

## Setup Local

```bash
git clone -b mark-1 https://github.com/realgrando/tyler.git
```

Copie `vault-template/` para o seu Obsidian com **Dataview**, **Templater** e **Metadata Menu** ativos ([SETUP_GUIDE.md](SETUP_GUIDE.md)), coloque `agent-skill/` no diretório de skills do seu agente (Antigravity CLI, Claude Code, etc.), personalize `cognitive_profile_template.md` e mande o primeiro *"Bom dia"*.

---

## Próximos Passos

No **MARK I** tudo ainda é construído e ajustado na mão mesmo — abrir arquivo Markdown, moldar o perfil cognitivo, refinar SOP por SOP e plugar direto no Obsidian — e já nasce forte a ideia de, lá na frente, padronizar cada bloco dessa arquitetura em um site ou app onde qualquer pessoa consiga customizar o próprio agente visualmente, escrevendo poucas linhas ou escolhendo templates em vez de editar arquivo manualmente. Mais importante ainda: o Obsidian não é o quebra-cabeça inteiro, é apenas a primeira peça. O norte final do **T.Y.L.E.R** é construir um **Jarvis de fato** — um sistema pessoal contínuo, inteligente e autônomo cobrindo rotina, engenharia, decisões e conhecimento. Os próximos MARKs vão desacoplando essa arquitetura peça por peça: primeiro um banco de dados indexador para consultar milhares de notas em milissegundos, depois um motor próprio de BI e análise comportamental, sensores de rotina e inércia, RAG profundo sobre todo o histórico e novas interfaces — tudo pensado para funcionar junto com o Obsidian como camada opcional ou de forma totalmente independente dele. Por enquanto, o laboratório segue aqui no código cru, evoluindo no uso real a cada versão.
