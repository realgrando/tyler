---
Created: 30-10-2026
Updated: 30-10-2026
Area: Agents
---

# SOP 04: SENSOR DE INÉRCIA, TERMODINÂMICA DO VAULT & AUTO-PAUSE/AUTO-WAKE

Motor generalista, autônomo e orientado a primeiros princípios que governa a termodinâmica de todas as macro-áreas do Segundo Cérebro (`Central/Study/`, `Central/Profissional/` e `Central/Pessoal/`), garantindo que o status de qualquer entidade reflita estritamente tração fática no mundo real e eliminando o acúmulo de desejos platônicos ou frentes fantasmas no estado ativo da mente.

---

## 1. PRINCÍPIO DA FIDELIDADE TÉRMICA & DUCK-TYPING GLOBAL

- **Fidelidade Fática vs. Desejo Platônico:**
  - O Vault é um espelho térmico de alta precisão da vida real, nunca um depósito de boas intenções.
  - Uma nota só tem o direito de permanecer com status ativo (`in_progress`) enquanto houver energia cinética comprovável fluindo por ela. O apego psicológico a uma frente não gera calor; apenas a ação física no mundo mantém a entidade viva.

- **Duck-Typing Universal & Herança Orientada a Objetos (OOP):**
  - O Sensor de Inércia atua sobre a superclasse abstrata `classTracked` (que herda de `classBase`), governando **qualquer nota do Vault** a partir do sexteto canônico unificado:
    `[inbox, in_progress, paused, waiting, done, canceled]`
  - O status ativo governado pelo sensor é estritamente:
    `Status: in_progress`
  - Todas as entidades ativas (`classSubject`, `classCourse`, `classBook`, `classPro`, `classVenture`, `classGoal`, `classMetric`) estendem formalmente `classTracked`, padronizando o ciclo de vida.
  - Abrange indistintamente:
    - `Central/Study/` -> Matérias mestras (`classSubject`), Cursos (`classCourse`), Aulas, Livros (`classBook`) e trilhas de formação.
    - `Central/Profissional/` -> Ventures ativas (`classVenture`), Projetos e artefatos (`classPro`), features, propostas comerciais e pipelines.
    - `Central/Pessoal/` -> Metas táticas (`classGoal` em Weekly/Monthly/Annual), métricas quantitativas (`classMetric`), protocolos do Ciclo ativo e projetos pessoais.

- **Janela Padrão de Inércia (TTL - Time To Live):**
  - **TTL Padrão = 3 dias corridos de rotina ativa.** Três dias consecutivos sem qualquer evidência factual de trabalho constituem resfriamento crítico e acionam a presunção de inércia.
  - **Calibração Específica por Entidade (`inertia_ttl`):** Caso uma frente exija naturalmente uma cadência diferente (ex: uma matéria universitária com blocos semanais, ou um projeto de ciclo longo quinzenal), a nota pode conter a propriedade opcional no YAML:
    `inertia_ttl: <dias>` (ex: `inertia_ttl: 7`).
  - Se omitido, aplica-se inflexivelmente o padrão de **3 dias**.

---

## 2. INFERÊNCIA CONTEXTUAL DE PROVA DE TRABALHO (PoW)

O Agente não depende de regras engessadas; ele opera por inferência contextual profunda a partir de primeiros princípios para atestar se houve **Prova de Trabalho (Proof of Work - PoW)** real nos últimos 3 dias, cruzando três fontes de verdade do ecossistema:

- **Fonte 1: Mutação Física no Sistema de Arquivos (Disco):**
  - Edição substancial de conteúdo na própria nota (novas seções, anotações, sínteses ou código).
  - Criação ou mutação em notas filhas e instrumentos vinculados (ex: novas aulas dentro de `Lessons/`, notas conceituais em `Subjects/`, atas de reunião ou rascunhos de propostas).
  - Modificações em repositórios de código vinculados ao projeto.
- **Fonte 2: Registros Factuais no Gravador de Voo & Daily Notes:**
  - Menção a entregas no `exec_shipped: true` da Daily do dia.
  - Registro de foco de estudo em `poly_study_focus`, domínios tocados em `poly_domains` ou entidades em `ctx_entities`.
  - Registros cronológicos densos em `state/today_stream.md` e na narrativa existencial de `The Day`.
- **Fonte 3: Entradas no Histórico de Versões / Git:**
  - Commits e alterações reais registradas no versionamento.

---

## 3. MECANISMO DE AUTO-PAUSE (RESFRIAMENTO DE ENTIDADES)

1. **Detecção de Inércia:**
   - Se uma entidade com `Status: in_progress` passar pelo TTL sem nenhuma Prova de Trabalho registrada, o Agente altera seu status para:
     `Status: paused`
   - Atualiza `Updated: DD-MM-YYYY HH:mm`.
2. **Notificação Discreta:**
   - O Agente registra no `state/today_stream.md`:
     `[HH:MM] [INÉRCIA/AUTO-PAUSE] <NomeDaEntidade> pausada por inércia (>3 dias sem PoW).`
   - Informa o usuário no Fechamento Noturno de forma sóbria:
     `"Notei que <NomeDaEntidade> não teve movimentação nos últimos 3 dias; congelei o status para 'paused' para manter seu foco limpo nas frentes que estão realmente andando."`

---

## 4. MECANISMO DE AUTO-WAKE (AQUECIMENTO AUTOMÁTICO)

1. **Detecção de Retomada:**
   - Se uma entidade com `Status: paused` receber uma nova aula, commit, anotação ou menção de foco na Daily, o Agente acorda a entidade imediatamente:
     `Status: in_progress`
   - Atualiza `Updated: DD-MM-YYYY HH:mm`.
2. **Registro:**
   - Registra no `state/today_stream.md`:
     `[HH:MM] [TERMODINÂMICA/AUTO-WAKE] <NomeDaEntidade> reativada para in_progress após nova atividade fática.`
