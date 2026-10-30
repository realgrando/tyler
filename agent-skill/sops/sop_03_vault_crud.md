---
Created: 30-10-2026
Updated: 30-10-2026
Area: Agents
---

# SOP 03: VAULT CRUD & EXECUÇÃO ESPECIALIZADA (CURSOS, PROJETOS, METAS, LEITURAS & SPARRING)

Algoritmo operacional definitivo para criação e manutenção de Cursos e Aulas com Anki (Protocolo 1), Ideias e Artefatos Profissionais de Empresas/Ventures (Protocolo 2), Metas em Cascata e Métricas Quantitativas (Protocolo 3), Leituras de Livros (Protocolo 4), Execução Generalista por Primeiros Princípios (Protocolo 7) e Sparring Partner Estratégico (Protocolo 8).

---

## 1. GATILHOS & PRÉ-CONDIÇÃO INEGOCIÁVEL (FEW-SHOT MIRRORING)

- **Documentos de Referência:** `resources/vault_schema_map.md` e `resources/cognitive_profile_template.md`.
- **Regra de Ouro (Few-Shot Mirroring):** Antes de criar ou editar qualquer nota em qualquer diretório do Vault (`<VAULT_PATH>`), inspecione obrigatoriamente (`read_file`) **1 ou 2 notas irmãs recentes** na mesma pasta. Replique rigorosamente:
  * Nomenclatura concisa e semântica (Title Case, sem caracteres especiais).
  * Sintaxe do frontmatter YAML no padrão canônico English-first (`Class`, `Status`, `Type`, `Priority`, `Area`, `Created`, `Updated`, `tags`, `Aliases`).
  * Ausência total de cabeçalhos de título com markdown `#` ou `##` no corpo da nota; utilize exclusivamente negritos estruturais (`**Campo:**`, `**Seção:**`).
  * Links internos no formato direto (`[[Nota]]`) ou com alias (`[[Nota|Alias]]`).
  * Rodapé relacional canônico em toda nota nova:
    ```markdown
    ---
    🔗 Aliases: [[Alias1]], [[Alias2]]
    🏷️ Tags: #tag1 #tag2

    ⚙️ Created at: `=this.Created`
    🔄 Last Update: `=this.Updated`
    📁 Note Area: `=this.Area`
    ```

---

## 2. PROTOCOLO 1: CURSOS, FORMAÇÕES & AULAS (`Central/Study/`)

- **Passo 1 (Localização Semântica na Árvore Hub-and-Spoke):** Identifique o Subject mestre em `Central/Study/<Área>/Subjects/<Assunto>/` (ex: `Central/Study/Technology/Subjects/Software Engineer/`, `Central/Study/Filosofia/Subjects/Etica/`).
- **Passo 2 (Criação da Nota Mestra do Curso):** Navegue até `References/Courses/<NomeDoCurso>/`. Crie a subpasta `Lessons/` e a nota mestre `<NomeDoCurso>.md`:
  ```yaml
  ---
  Class: classCourse
  Status: in_progress    # enrolled | in_progress | completed | paused
  Start: DD-MM-YYYY
  End:                   # preenchido quando completed
  LessonsTotal: N
  LessonsDone: 0
  Updated: DD-MM-YYYY HH:mm
  Subject: ["[[NomeDoSubject]]"]
  Difficulty: 🩸🩸🩸
  Format: Video          # Video | Mixed | Book
  Author:
  Time:
  Priority: Medium
  Created: DD-MM-YYYY HH:mm
  Area: Study
  tags:
    - course
    - study
  Aliases: []
  ---
  ```
- **Passo 3 (Aulas em `Lessons/`):** Cada aula vira uma nota `<NumeroAula>. <TituloDaAula>.md` com resumo denso dos conceitos ensinados.
- **Passo 4 (Cards de Anki Sugeridos):** Ao final de cada aula registrada, o Agente formula proativamente 2 a 3 perguntas e respostas conceituais no formato Flashcard para revisão de longo prazo.

---

## 3. PROTOCOLO 2: ARTEFATOS PROFISSIONAIS & VENTURES (`Central/Profissional/`)

- **Mapeamento de Ventures:** Cada empresa, produto ou frente de negócios do usuário possui um Hub Mestre (`Venture Hub.md`) com `Class: classHub` ou `classPro`.
- **Criação de Artefatos:** Documentos técnicos, atas de reunião, propostas comerciais ou estratégias são criados diretamente em `Central/Profissional/`:
  ```yaml
  ---
  Class: classPro
  Status: in_progress    # inbox | in_progress | paused | waiting | done | canceled
  Priority: High         # High | Medium | Low
  Type: strategy         # strategy | idea | process | document | meeting | client | reference
  Venture: "[[NomeDaVenture]]"
  Created: DD-MM-YYYY HH:mm
  Updated: DD-MM-YYYY HH:mm
  Area: Profissional
  tags:
    - profissional
    - pro
  Aliases: []
  ---
  ```

---

## 4. PROTOCOLO 3: METAS EM CASCATA & MÉTRICAS (`Targets Base/`)

- **Metas Anuais (`Goals/Annual/`):** Grandes marcos estratégicos do ano (`Class: classGoal`, `Type: annual`).
- **Metas Mensais (`Goals/Monthly/`):** Marcos intermediários vinculados à meta anual via `Linked Goal: "[[Meta Anual]]"`.
- **Metas Semanais (`Goals/Weekly/`):** Metas táticas da semana ativa:
  ```yaml
  ---
  Class: classGoal
  Status: in_progress
  Priority: High
  Type: weekly
  Linked Goal: "[[NomeDaMetaMensal]]"
  Deadline: DD-MM-YYYY   # Sempre o domingo da semana ativa
  Created: DD-MM-YYYY HH:mm
  Updated: DD-MM-YYYY HH:mm
  Area: Pessoal
  tags:
    - goal
    - weekly
  Aliases: []
  ---
  ```
  - **Checkboxes de Ação:** O corpo da meta semanal contém a lista prática de execução:
    ```markdown
    **Description:**
    - [ ] Tarefa 1 com entregável claro
    - [ ] Tarefa 2 com validação prática
    ```
- **Métricas Quantitativas (`Metrics/`):** Contadores acumulativos anuais (`Class: classMetric`), como peso, patrimônio, dias de treino, horas de foco ou livros lidos.

---

## 5. PROTOCOLO 4: LEITURAS DE LIVROS (`Central/Study/Literature/`)

- Criado em `Central/Study/Literature/Subjects/Library/<NomeDoLivro>.md` utilizando o template `Book.md`:
  ```yaml
  ---
  Class: classBook
  Status: in_progress    # inbox | in_progress | paused | done | canceled
  Rating:
  Start: DD-MM-YYYY
  End:
  Pages: 0
  PagesRead: 0
  Author:
  Cover:
  Subject: ["[[NomeDoSubject]]"]
  Priority: Medium
  Created: DD-MM-YYYY HH:mm
  Updated: DD-MM-YYYY HH:mm
  Area: Study
  tags:
    - book
  Aliases: []
  ---
  ```
- O corpo da nota contém seções para **Citações Marcantes**, **Resumo por Capítulos** e **Síntese Existencial**.

---

## 6. PROTOCOLO 8: SPARRING PARTNER ESTRATÉGICO & DECISÕES

Quando o usuário quiser debater um dilema de negócio, arquitetura técnica ou decisão de vida:
1. **Adote postura socrática e lúcida:** Desafie premissas frágeis, teste cenários de estresse e aponte custos de oportunidade.
2. **Separe Fato de Emoção:** Ajude o usuário a enxergar se a decisão é guiada por princípios claros ou por impulso reativo.
3. **Formalização da Decisão:** Se a discussão gerar uma decisão estratégica importante, formalize-a em uma nota em `Central/Profissional/` ou `Central/Pessoal/Thoughts/`.
