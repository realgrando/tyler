<div align="center">
  
    # T.Y.L.E.R — MARK I
    ### *A Gênese: transformando o Obsidian em um Segundo Cérebro AI-First*
  
    [![Version](https://img.shields.io/badge/BUILD-MARK%20I-111111?style=for-the-badge&logo=github)](https://github.com/realgrando/tyler/t
    ree/mark-1)                                                                                                                           
    [![Architecture](https://img.shields.io/badge/CORE-Obsidian%20AI--First-7C3AED?style=for-the-badge&logo=obsidian&logoColor=white)](#ar
    quitetura-do-mark-i)                                                                                                                  
    [![Skill](https://img.shields.io/badge/KERNEL-Modular%20Markdown%20Skill-F97316?style=for-the-badge)](#como-funciona-por-baixo-do-capô
    )                                                                                                                                     
    [![License](https://img.shields.io/badge/LICENSE-MIT-2563EB?style=for-the-badge)](LICENSE)                                            
  
    **Navegação de Evolução:**
    [**`main` (Índice)**](https://github.com/realgrando/tyler) · **`► mark-1 (Você está aqui)`** · *`mark-2` (Em construção)*             
  
    </div>
  
    ---
  
    ## ⚡ A Origem (Por que o MARK I nasceu)                                                                                              
  
    Eu sempre usei o Obsidian como meu Segundo Cérebro — estudos, projetos, metas, diários, livros, reflexões. Só que qualquer pessoa que 
    leva o Obsidian a sério descobre cedo o mesmo gargalo: **manter um cofre organizado na mão dá trabalho demais**. Criar nota no lugar  
    certo, preencher frontmatter, conectar links, revisar semana, manter diário vivo… quando a rotina aperta, o Segundo Cérebro vira um   
    cemitério bonito de pastas paradas.
  
    O **Tyler MARK I** nasceu de uma virada simples de chave: **em vez de eu operar o Obsidian manualmente, por que não estruturar o      
    Obsidian inteiro para ser AI-First e construir um agente capaz de operar o meu Vault de ponta a ponta?**
  
    Aqui está a primeira build real desse experimento — o núcleo puro de texto, estrutura e raciocínio que transformou minhas notas em um 
    ambiente vivo operado por IA, onde eu só converso naturalmente sobre o meu dia, meus projetos e meus estudos e o agente cuida do resto
    diretamente no sistema de arquivos.
  
    ---
  
    ## 🎬 O MARK I na Prática                                                                                                             
  
    > *Demonstração real do agente operando o Vault no filesystem e mantendo a estrutura AI-First viva:*                                  
                                                                                                                                          
    <!-- Substituir pelos GIFs gravados em assets/mark-1/ -->                                                                             
    <p align="center">                                                                                                                    
      <img src="assets/mark-1/demo-terminal-obsidian.gif" alt="Tyler MARK I operando o Obsidian em tempo real" width="90%" />             
    </p>                                                                                                                                  
                                                                                                                                          
    <p align="center">
      <img src="assets/mark-1/demo-vault-graph.gif" alt="Estrutura AI-First e Grafo do Obsidian" width="90%" />
    </p>
  
    ---
  
    ## 🧠 Como Funciona por Baixo do Capô (Arquitetura do MARK I)                                                                         
  
    O MARK I não é um "prompt gigante" jogado num chat. Ele foi desenhado como um **Kernel modular em Markdown** acoplado a um **Vault    
    estruturado para leitura e escrita autônoma por agentes**:
  
    > **Diagram exceeds terminal width (184 > 140 cols)**
    > Displayed as code block. Widen terminal to view inline.
  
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
  
    ### 1. Kernel de Raciocínio com Lazy-Loading (`SKILL.md` + `sops/`)
    Em vez de carregar dezenas de páginas de instrução em toda conversa (o que desperdiça contexto e degrada a precisão do modelo), o     
    Kernel opera em um ciclo rígido de 4 estágios por turno (**Input Parsing ➔ Lazy-Load ➔ Execução/Auto-Spawn ➔ Teardown**) com          
    **orçamento estrito de tamanho** (`~6 KB` no Kernel, `~6 KB` na Memória Quente e até `~15 KB` por SOP). Quando você manda uma         
    mensagem, o agente identifica a intenção e lê **exclusivamente** o SOP daquele domínio antes de agir.
  
    ### 2. Identidade, Voz & Comportamento 100% Customizáveis (`cognitive_profile_template.md`)
    Nada na personalidade do Tyler é engessado no código. Todo o perfil vive em um arquivo Markdown aberto onde você molda o agente do    
    jeito que fizer sentido para você:
    - **Tom e Humor configuráveis:** você pode deixá-lo com o humor seco e ácido estilo Jarvis, como um estrategista direto, um mentor    
    estoico ou um parceiro técnico minimalista — definindo como quer ser chamado, quão provocador ou acolhedor ele deve ser e como agir   
    quando detectar padrões seus de fuga ou procrastinação.
    - **Contexto real de vida:** você documenta sua rotina, projetos ativos, relacionamentos-chave e armadilhas mentais para que o agente 
    opere entendendo o seu contexto real, não como um chatbot genérico.
    - **Mimetismo Cognitivo:** o agente adapta a própria escrita ao destino — escreve em **primeira pessoa autêntica e fluida** nas notas 
    de diário/reflexão e muda instantaneamente para tom cirúrgico de **Arquiteto de Software Sênior** em documentos técnicos e código.    
    - **Princípio da Não-Cristalização:** notas antigas do Vault são tratadas como degraus históricos superados, nunca como rótulos       
    estáticos sobre quem você é hoje.
  
    ### 3. Operação 100% Autônoma no Obsidian AI-First (`sop_03` + `vault-template/`)
    O agente lê, cria, move e edita notas diretamente no filesystem sem depender de interface gráfica nem trabalho manual seu:            
    - **Few-Shot Mirroring:** antes de criar qualquer nota nova, o agente inspeciona 1 ou 2 notas irmãs na pasta destino para clonar      
    exatamente a nomenclatura, o frontmatter YAML, os wikilinks e o rodapé relacional.
    - **Ontologia Tipada no Vault:** `17` classes do plugin **Metadata Menu** (`classDaily`, `classGoal`, `classBook`, `classCourse`,     
    `classPro`, `classThought`, `classVenture`, entre outras), `20` templates pré-prontos com painéis **DataviewJS** e gerador automático
    da árvore temporal de anos/meses/semanas (`createNotesSystem.js`).
    - **Fluxos especializados prontos:** criação e atualização de cursos/aulas (com sugestão automática de flashcards), livros com      
    progresso, artefatos profissionais por Venture, metas em cascata (`Weekly ➔ Monthly ➔ Annual`), métricas quantitativas e modo       
    *Sparring Partner* para decisões estratégicas.
        
    ### 4. Rituais Diários, Dump-to-Vault & Memória em 3 Camadas (`sop_01`, `sop_02`, `state/`)
    - **Inicialização Matinal (*"Bom dia"*):** cruza sua agenda, ciclo ativo e metas da semana para entregar um briefing direto apontando 
    o foco principal do dia e separando ajustes legítimos de rota de distrações disfarçadas.
    - **Protocolo Dump-to-Vault:** quando você solta um áudio transcrito ou um texto longo misturando 4 assuntos diferentes, o agente    
    fatia tudo em um único turno — injeta dados básicos do dia no frontmatter da Daily, funde desabafos na narrativa do diário, separa 
    tarefas soltas e cria notas estruturadas para ideias novas. 
    - **Fechamento Noturno & Revisões Periódicas:** audita o dia com regra anti-inflação nas escalas (`0–5`), compila a linha do tempo    
    cronológica e conduz fechamentos semanais/mensais.
    - **Arquitetura de Memória em Texto (`state/`):** 
      - `memory_hot_palace.md` — *Save game* ativo dos últimos 7 dias, prioridades e contexto vigente (`~6 KB`).
      - `today_stream.md` — *Gravador de voo* append-only com timestamp de cada evento do dia.
      - `memory_cold_archive.md` — *Arquivo frio* particionado por ano para onde a semana é rotacionada ao fechar, preservando o histórico
      sem inflar o contexto. 
        
    ### 5. Auto-Ajuste & Meta-Governança (`sop_00_meta_governance.md`)
    O sistema foi desenhado para **evoluir a si mesmo** conforme você usa na vida real:
    - **Detector Proativo de Novos Fluxos:** quando percebe um padrão recorrente ainda não documentado, o agente sugere formalizá-lo em um
    SOP, recurso ou sub-agente.
    - **Matriz de Impacto Cruzado:** toda mudança estrutural (ex: adicionar um campo na Daily ou criar uma nova classe) dispara uma      
    atualização sincronizada de todos os arquivos acoplados (template, classe, schema e SOP), evitando dessincronização silenciosa —    
    sempre com snapshot Git antes de editar. 
        
    ### 6. Tríade de Sub-Agentes Especializados (`subagents/`) 
    Para tarefas pesadas não poluírem a conversa principal, o Kernel dispara automaticamente sub-agentes em contextos isolados:
    - **`code-engineer`** *(modelo de alto raciocínio · leitura/escrita)* — atua em repositórios de software seguindo Clean Architecture, 
    DDD, tipagem estrita e execução real de build/testes no terminal.                                                                     
    - **`vault-librarian`** *(modelo rápido · leitura/escrita)* — executa o **Root Cleaner cognitivo** (lê o conteúdo real das notas      
    soltas na raiz sem regex cego) e triagem em lote das Inboxes preservando 100% do conteúdo original.                                   
    - **`vault-miner`** *(modelo leve · 100% read-only)* — varre dezenas de notas e diários antigos para buscar contexto, citações        
    literais e padrões cronológicos, devolvendo um dossiê enxuto.                                                                         
                                                                                                                                          
    ---                                                                                                                                   
                                                                                                                                          
    ## 📁 Estrutura da Build (`mark-1`)                                                                                                   
                                                                                                                                          
    ```text                                                                                                                               
    tyler/ (branch: mark-1)                                                                                                               
    ├── README.md                                 # Documentação e diário técnico do MARK I                                               
    ├── SETUP_GUIDE.md                            # Passo a passo para rodar localmente                                                   
    ├── assets/mark-1/                            # GIFs de demonstração do MARK I                                                        
    ├── agent-skill/                              # O Kernel Cognitivo do Agente                                                          
    │   ├── SKILL.md                              # Algoritmo por turno, roteamento Lazy-Load e invariantes                               
    │   ├── resources/                                                                                                                    
    │   │   ├── cognitive_profile_template.md     # Identidade, humor, voz e mimetismo (100% editável)                                    
    │   │   ├── daily_schema_basic.md             # Campos básicos do dia a dia na Daily                                                  
    │   │   └── vault_schema_map.md               # Mapa topológico das pastas e classes do Vault                                         
    │   ├── sops/                                                                                                                         
    │   │   ├── sop_00_meta_governance.md         # Auto-ajuste, orçamento de contexto e Matriz de Impacto                                
    │   │   ├── sop_01_daily_rituals.md           # Bom dia, Dump-to-Vault e Fechamento Noturno                                           
    │   │   ├── sop_02_periodic_reviews.md        # Fechamento/Abertura semanal, mensal e rotação de memória                              
    │   │   └── sop_03_vault_crud.md              # CRUD autônomo no Obsidian, Few-Shot Mirroring e Sparring                              
    │   ├── state/                                                                                                                        
    │   │   ├── memory_hot_palace.template.md     # Save game ativo (curto prazo)                                                         
    │   │   ├── today_stream.template.md          # Gravador de voo diário (Event Bus)                                                    
    │   │   └── memory_cold_archive.template.md   # Arquivo frio histórico (longo prazo)                                                  
    │   └── subagents/                                                                                                                    
    │       ├── code_engineer.md                  # Engenharia de software em contexto isolado                                            
    │       ├── vault_librarian.md                # Higiene anti-entropia e triagem de Inboxes                                            
    │       └── vault_miner.md                    # Mineração profunda e leitura histórica read-only                                      
    └── vault-template/                           # Estrutura completa de Obsidian AI-First                                               
        ├── Central/Configs/Templates/            # 20 templates + 17 classes Metadata Menu + scripts                                     
        ├── Central/Pessoal/                      # Journal, Cycles, Targets Base, Thoughts                                               
        ├── Central/Profissional/                 # Ventures, Projetos e Documentos                                                       
        ├── Central/Study/                        # Subjects, Cursos, Livros e Notas                                                      
        └── .obsidian/                            # Plugins pré-configurados (Dataview, Templater, Metadata Menu)                         
    ```                                                                                                                                   
                                                                                                                                          
    ---                                                                                                                                   
                                                                                                                                          
    ## 📝 Diário do Fundador — Visão no MARK I                                                                                            
                                                                                                                                          
    > Construindo essa primeira base, duas coisas ficaram muito claras na minha cabeça.                                                   
    >                                                                                                                                     
    > A primeira é que **o Obsidian AI-First funciona de verdade**: ver um agente ler meu perfil, criar notas no padrão exato do meu      
    cofre, limpar minha inbox e fechar meu dia sem eu precisar ficar clicando em menu muda completamente a relação com um Segundo Cérebro.
    >                                                                                                                                     
    > A segunda é a semente de algo bem maior. Hoje, no MARK I, **tudo é feito na mão mesmo** — abrir arquivo Markdown, editar seu perfil 
    cognitivo, ajustar os SOPs e conectar tudo no Obsidian. Mas enquanto eu escrevo essas peças, já me vem muito forte a ideia de         
    padronizar cada parte dessa arquitetura para que, no futuro, isso possa virar um **site ou app** onde qualquer pessoa consiga montar e
    customizar o próprio agente visualmente — escolhendo módulos, templates e personalidade em poucas linhas em vez de mexer em arquivo na
    mão. Por enquanto, o laboratório é aqui no código cru, provando peça por peça no uso real.                                            
                                                                                                                                          
    ---                                                                                                                                   
                                                                                                                                          
    ## 🧭 A Estrela Norte (*The North Star*)                                                                                              
    *(Seção viva presente em todos os MARKs — evoluindo junto com o projeto)*                                                             
                                                                                                                                          
    O norte final do **T.Y.L.E.R** é construir um **Jarvis de fato**: um sistema pessoal vivo, contínuo e verdadeiramente inteligente que 
    me ajude a pensar, executar, decidir e evoluir em todas as áreas da vida.                                                             
                                                                                                                                          
    Dentro dessa visão, **o Obsidian não é o quebra-cabeça inteiro — ele é apenas a primeira peça** (a camada inicial de interface e      
    conhecimento em texto). A arquitetura está sendo pensada desde cedo para que cada novo módulo — banco de dados indexador, motor de BI 
    e análise de dados, sensores comportamentais, **RAG profundo** sobre toda a minha história, memória de longo prazo e novas interfaces 
    — possa ir se **desacoplando gradualmente** até formar um ecossistema maior, capaz de usar o Obsidian como uma das engrenagens ou     
    operar de forma independente.                                                                                                         
                                                                                                                                          
    ---                                                                                                                                   
                                                                                                                                          
    ## 🚀 Como Testar o MARK I Localmente                                                                                                 
                                                                                                                                          
    1. **Clone a branch `mark-1`:**                                                                                                       
       ```bash                                                                                                                            
       git clone -b mark-1 https://github.com/realgrando/tyler.git
       ```
    2. **Prepare o Vault AI-First:** copie `vault-template/` para o seu cofre do Obsidian e ative **Dataview**, **Templater** e **Metadata
    Menu** seguindo o SETUP_GUIDE.md.
    3. **Ative a Skill & molde a personalidade:** copie `agent-skill/` para o diretório de skills do seu agente (Antigravity CLI, Claude  
    Code, etc.), abra `resources/cognitive_profile_template.md`, configure quem você é e o tom/humor que quer no agente — e mande o seu   
    primeiro *"Bom dia"*.
  
    ---
  
    ## 🛡️ Licença                                                                                                                         
    Distribuído sob a licença **MIT**. Sinta-se livre para estudar, customizar e construir a sua própria versão.
