---
Created: 30-10-2026
Updated: 30-10-2026
Area: Agents
---

# MAPA TOPOLÓGICO DO VAULT, CLASSES METADATAMENU & CATÁLOGO DE TEMPLATES

Fonte Única da Verdade (SSOT) sobre a árvore de diretórios do Vault, a hierarquia de classes do plugin MetadataMenu, os templates oficiais e os motores relacionais Dataview/DataviewJS.

---

## 1. TOPOLOGIA GERAL DO VAULT

- **Raiz do Vault (`<VAULT_PATH>/`):**
  - **Central/**: Diretório mestre onde reside 100% da vida ativa, estudos, trabalho, diários e configurações.
  - **Excalidraw/**: Biblioteca de diagramas visuais (plugin Excalidraw).
  - *Notas avulsas na raiz:* Arquivos transitórios que aguardam triagem pelo subagente Vault Librarian (`subagents/vault_librarian.md`).

- **Central/Study/ (Centro Acadêmico & Aprendizagem - Estrutura Recursiva Hub-and-Spoke):**
  - Todo Subject possui uma pasta `<NomeDoSubject>/` e uma nota mestra `<NomeDoSubject>.md` (`Class: classSubject`), acompanhada das subpastas:
    - `Notes/` (`Articles/`, `Medias/` e notas atômicas)
    - `References/` (`Courses/<NomeDoCurso>/<NomeDoCurso>.md` + `Lessons/`, `External/`, `Persons/`)
    - `Subjects/` (Sub-assuntos recursivos que repetem a mesma árvore)
  - **Exemplos de Subjects Comuns:** `Computer Science`, `Software Engineer`, `Artificial Inteligence`, `Filosofia`, `Literature` (`Subjects/Library/` para livros `classBook`), `Health`, `Marketing`, `Math`, `Idiomas`, `Design`, e `1. Inbox/`.

- **Central/Profissional/ (Ventures, Projetos & Negócios):**
  - **Hubs Mestres (`Class: classHub` ou `classPro`, `Type: venture | project`):** Notas centrais que representam suas empresas, produtos ou frentes de negócio.
  - **Tipos de Artefatos (`Type` em `classPro`):** `strategy`, `idea`, `process`, `document`, `meeting`, `client`, `reference`, vinculados à empresa via `Venture: "[[NomeDaVenture]]"`.
  - **Caixa de Entrada:** `Central/Profissional/1. Inbox/`.

- **Central/Pessoal/ (Vida, Rotina, Metas & Identidade):**
  - **Cycles/**: Notas de ciclo de foco de 6 a 8 semanas (`Class: classCycles`).
  - **Targets Base/** (Sistema de Metas em Cascata):
    - `Goals/Annual/` (`Class: classGoal`, `Type: annual`)
    - `Goals/Monthly/` (`Class: classGoal`, `Type: monthly`, vinculado via `Linked Goal: "[[Meta Anual]]"`)
    - `Goals/Weekly/` (`Class: classGoal`, `Type: weekly`, vinculado via `Linked Goal: "[[Meta Mensal]]"`, `Deadline: DD-MM-YYYY`, checkboxes `- [ ]` em `Description`)
    - `Metrics/` (`Class: classMetric`, contadores quantitativos anuais com barra de progresso)
  - **Journal/** (Estrutura Temporal Automatizada):
    - `<YYYY>/<YYYY>-Y.md` (Anual) -> `<MonthName>-<MM>/<monthname>-<mm>.md` (Mensal) -> `Week-<WW>/week-<ww>.md` (Semanal) e `<DD-MM-YYYY>.md` (Daily `classDaily`).
  - **Thoughts/**: `Pessoal Notes/`, `Relation Notes/`, `Mental Notes/` (`Class: classThought`).
  - **Caixa de Entrada:** `Central/Pessoal/1. Inbox/`.

- **Central/Configs/ (Infraestrutura do Sistema):**
  - `Templates/`: Modelos Templater (`Daily.md`, `Weekly.md`, `Monthly.md`, `Annual.md`, `Subject.md`, `Course.md`, `Goal Weekly.md`, `Goal Monthly.md`, `Goal Anual.md`, `Metric.md`, `Profissional.md`, `Venture Hub.md`, `Cycle.md`, `Book.md`, `Person.md`, `Movie.md`, `Studio Note.md`, `Thought.md`, `Note.md`, `Study.md`).
  - `Templates/Scripts/createNotesSystem.js`: Script de inicialização automática da árvore temporal.
  - `Templates/Class/`: Definições de classes do MetadataMenu.

---

## 2. HIERARQUIA DE CLASSES DO PLUGIN METADATAMENU

O sistema utiliza Orientação a Objetos no Vault através do plugin Metadata Menu. Todas as classes derivam de uma base comum:

```text
classBase (propriedades universais: Created, Updated, Area, tags, Aliases)
   │
   ├── classTracked (adiciona Status: [inbox, in_progress, paused, waiting, done, canceled], Priority)
   │      │
   │      ├── classSubject (Matérias e Hubs de Estudo)
   │      ├── classCourse (Cursos com contagem de aulas e progresso)
   │      ├── classBook (Livros com leitura, autor, páginas e rating)
   │      ├── classPro (Artefatos profissionais vinculados a Ventures)
   │      ├── classVenture (Empresas e grandes ventures)
   │      ├── classGoal (Metas anuais, mensais e semanais em cascata)
   │      ├── classMetric (Métricas quantitativas com Deadline e Target)
   │      └── classCycles (Ciclos de foco e rotina biológica)
   │
   ├── classDaily (84 propriedades de telemetria biológica, execução e psicologia)
   ├── classThought (Reflexões, ensaios e notas mentais)
   ├── classPerson (Fichas de mentores, referências e parceiros)
   ├── classMovie (Catálogo cultural de cinema e séries)
   └── classHub (Dashboards e pontos de agregação Dataview)
```

---

## 3. CATÁLOGO DE TEMPLATES & COMPATIBILIDADE DATAVIEW

| Template | FileClass | Pasta Canônica | Função Relacional |
| :--- | :--- | :--- | :--- |
| `Daily.md` | `classDaily` | `Central/Pessoal/Journal/<YYYY>/.../` | Dashboard diário DataviewJS, telemetria e diário |
| `Weekly.md` | - | `Central/Pessoal/Journal/<YYYY>/.../` | Agregação das 7 Dailies da semana e metas ativas |
| `Monthly.md` | - | `Central/Pessoal/Journal/<YYYY>/` | Visão mensal consolidada e metas do mês |
| `Annual.md` | - | `Central/Pessoal/Journal/<YYYY>/` | Tema mestre do ano e metas anuais |
| `Cycle.md` | `classCycles` | `Central/Pessoal/Cycles/` | Grade de treinos, dieta, foco e rotina base |
| `Goal Weekly.md` | `classGoal` | `Targets Base/Goals/Weekly/` | Tarefas táticas `- [ ]` da semana com deadline domingo |
| `Goal Monthly.md` | `classGoal` | `Targets Base/Goals/Monthly/` | Marcos do mês linkados à meta anual |
| `Goal Anual.md` | `classGoal` | `Targets Base/Goals/Annual/` | Grandes marcos do ano |
| `Metric.md` | `classMetric` | `Targets Base/Metrics/` | Contadores com barra de progresso visual |
| `Subject.md` | `classSubject` | `Central/Study/<Área>/Subjects/` | Hub de matéria com listagem automática de notas |
| `Course.md` | `classCourse` | `Central/Study/.../Courses/` | Aulas com checkboxes e progresso |
| `Book.md` | `classBook` | `Central/Study/Literature/.../` | Ficha de leitura com citações e síntese |
| `Profissional.md` | `classPro` | `Central/Profissional/` | Documentos, estratégias e atas vinculadas à venture |
| `Venture Hub.md` | `classHub` | `Central/Profissional/` | Dashboard da empresa com projetos e metas |
| `Note.md` | `classBase` | Qualquer subpasta `Notes/` | Nota atômica Zettelkasten pura |
| `Thought.md` | `classThought` | `Central/Pessoal/Thoughts/` | Ensaios livres e descompressão mental |

---

## 4. CONVENÇÕES INEGOCIÁVEIS DE FORMATAÇÃO

1. **Frontmatter English-First:**
   - Propriedades YAML sempre em inglês (`Class`, `Status`, `Created`, `Updated`, `Area`, `Priority`).
2. **Zero Cabeçalhos `#` no Corpo de Notas:**
   - O corpo das notas estruturadas não utiliza marcadores de título markdown `#` ou `##`. A hierarquia visual é feita exclusivamente através de negritos estruturais:
     `**Seção:**` ou `**Campo:**`.
3. **Rodapé Relacional Canônico:**
   - Toda nota criada deve conter no final:
     ```markdown
     ---
     🔗 Aliases: [[Alias1]]
     🏷️ Tags: #tag1

     ⚙️ Created at: `=this.Created`
     🔄 Last Update: `=this.Updated`
     📁 Note Area: `=this.Area`
     ```
