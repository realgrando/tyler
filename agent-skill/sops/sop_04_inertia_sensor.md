---
Created: 29-10-2026 16:45
Updated: 04-12-2026 11:40
Area: Agents
---

**SOP 04: SENSOR DE INÉRCIA & TERMODINÂMICA DO VAULT (`tyler-core` + `vault_kinetic_engine.py`)**
Manual algorítmico seco para governança termodinâmica das entidades `classTracked` no Obsidian Vault v5.0.
- **Dependências (SSOT):** `resources/vault_ontology_guide.md` (classes `classTracked`, 6 status canônicos e janelas `inertia_ttl`).

---

**1. REGRAS DE ESTADO TÉRMICO (`classTracked`)**
1. **Fidelidade Fática (Proof-of-Work):** Uma nota só permanece em `Status: in_progress` enquanto houver atividade comprovável nela ou em sua sub-árvore autorizada dentro da janela `inertia_ttl` (`3d` Sprints/Metas, `5d` Cursos/Projetos, `7d` Livros/Subjects, `14d` Ventures/Métricas).
2. **Sexteto Canônico Estrito:** Exclusivamente `inbox | in_progress | paused | waiting | done | canceled`.
3. **Invariante do Anki:** Revisar flashcards no Anki mantém a retenção biológica, mas **não** substitui Proof-of-Work de leitura/aulas no Vault.
4. **Nascimento Contido (`classSubject`):** Novos Subjects nascem com `Status: paused` (template `Subject.md`) e só acordam por Proof-of-Work de Zettels/MOCs próprios ou promoção explícita.

---

**2. PROPAGAÇÃO BOTTOM-UP COM CONTENÇÃO ESTRITA (AUTO-WAKE VIA `--pow`)**
Quando `tyler-core note <create|update|progress> --pow` ou `tyler-core ingest --wake "[[Nota]]"` é executado:
1. **Passo 1 (Aquecimento da Nota Alvo):** Atualiza `Updated: DD-MM-YYYY HH:mm`, `mtime` físico e promove `inbox | paused` ➔ `Status: in_progress` (exceto `Root Subjects`, `classVenture`, `Book/Course` com `Current <= 0`, ou criação cujo status efetivo seja `paused/inbox`).
2. **Passo 2 (Contenção na Subida pela Árvore `Parent`):**
   - `classLiterature` ➔ incrementa `Current` no `classCourse`/`classBook` pai e **PARA nele** (nunca sobe para `Sub-Subject`).
   - `classBook` / `classCourse` (`Current > 0`) ➔ aquece apenas a si mesmo e **PARA nele**.
   - `classZettel` ➔ aquece `MOC (se houver) ➔ Sub-Subject` imediato e **PARA nele** (nunca sobe para `Root Subject`).
   - `classDoc` ➔ aquece `classProject` imediato e **PARA nele** (nunca sobe para `classVenture`).
3. **Passo 3 (Promoção Automática para `done`):** Se `Current >= Target`, define `Status: done` e `Completed_At: "DD-MM-YYYY"`.
4. **Passo 4 (Log Transacional):** Registra o evento na tabela `kinetic_events` de `state/tyler_memory.db`.

---

**3. RESFRIAMENTO AUTOMÁTICO SIMÉTRICO (AUTO-PAUSE VIA `--tick`)**
- Executado automaticamente no `tyler-core boot` e no timer `tyler-morning-boot.timer` (05h00):
  `python3 scripts/vault_kinetic_engine.py --tick`
- Qualquer entidade `in_progress` cuja sub-árvore autorizada tenha ultrapassado o `inertia_ttl` sem atividade sofre downgrade autônomo para `Status: paused`. Por simetria com a Contenção Cinética, `classSubject` herda calor apenas de filhos `classZettel` (nunca de `classCourse`, `classBook` ou sub-subjects filhos).
