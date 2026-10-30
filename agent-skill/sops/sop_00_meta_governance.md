---
Created: 25-10-2026 20:25
Updated: 29-10-2026 16:45
Area: Agents
---

**SOP 00: META-GOVERNANÇA, IMPACTO CRUZADO & AUTO-EVOLUÇÃO (TYLER v3.0)**
Constituição Técnica que rege como o próprio Agente evolui, cria ou edita seus protocolos, subagentes, scripts e schemas pelos próximos 5 anos, impedindo regressão ao monólito e garantindo consistência transacional e lógica entre arquivos.

---

**1. GATILHO EXPLÍCITO & DETECTOR PROATIVO DE EVOLUÇÃO**
- **Gatilho Explícito:** Sempre que o Usuário ordenar: *"Agente, crie um novo protocolo"*, *"Agente, acho que deveríamos adicionar essa ação recorrente na Skill"*, *"Aprenda essa regra"*, *"Ajuste o YAML"* ou *"Refatore sua arquitetura"*.
- **Detector Proativo (Obrigatório):** Se o Usuário pedir ou relatar algo inédito que represente um padrão recorrente, preferência operacional ou fluxo novo que ainda não consta em `sops/` ou `subagents/`, o Agente executa a tarefa (via First Principles) e, **ao final da resposta, sugere proativamente**:
  *"Usuário, percebi que esse fluxo/regra ainda não está formalizado na nossa arquitetura. Quer que eu registre isso em `sops/sop_0X_...` (ou crie um novo subagente/script) seguindo nossa governança?"*

---

**2. REGRA DO ORÇAMENTO DE CONTEXTO (TOKEN & SIZE BUDGET)**
- **`SKILL.md` (Kernel Mestre):** Máximo rígido de **~6 KB** (~150 linhas). Contém apenas identidade, roteamento, ferramentas e invariantes.
- **`state/memory_hot_palace.md` (Memória Quente / Curto Prazo):** Máximo de **~6 KB** Contém APENAS o save game ativo (ciclo vigente, prioridades da semana, matérias ativas e janela rolante dos últimos 7 dias). Ao estourar, dados >7 dias são transferidos para o arquivo frio.
- **`state/memory_cold_archive_YYYY.md` (Memória Fria / Longo Prazo):** **Sem limite de tamanho.** Arquivo particionado por ano, *append-only*, lido exclusivamente sob demanda via grep, SQLite ou subagente de pesquisa.
- **`sops/sop_0X_*.md` (`sop_00_meta_governance`, `sop_01_daily_rituals`, `sop_02_periodic_reviews`, `sop_03_vault_crud`, `sop_04_inertia_sensor`) e `subagents/*.md` (`code_engineer.md`, `vault_librarian.md`, `vault_miner.md`):** Máximo de **~15 KB** (~300 linhas) por arquivo. Se um módulo ultrapassar esse limite, deve ser decomposto.
- **Fonte Única da Verdade (SSOT via Symlinks):** Todos os arquivos físicos vivem em `<SKILL_DIR>/` e são espelhados via symlinks em `<VAULT_PATH>/Central/Agents/`.

---

**3. ÁRVORE DE DECISÃO ESTRITA PARA NOVAS CAPACIDADES**

1. **Caso 1 — Script / Utilitário CLI Determinístico (`~/.agents/scripts/`):**
   - Tarefas mecânicas (regex, cálculos, chamadas de API, I/O bruto) viram script em `~/.agents/scripts/` com permissão de execução (`chmod +x`) e symlink em `~/.local/bin/`. **Proibido criar SOP longo.** Adicione apenas **1 linha** na Tabela de Ferramentas CLI do `SKILL.md`.
2. **Caso 2 — Regra ou Ajuste em Domínio Existente:**
   - Edite **exclusivamente** o arquivo `sops/sop_0X_*.md` ou `resources/*.md` correspondente. Proibido duplicar a regra no `SKILL.md` ou no `memory_hot_palace.md`.
3. **Caso 3 — Novo Domínio Operacional Complexo ou Subagente Isolado:**
   - Se for um fluxo multi-etapas novo de raciocínio -> crie `sops/sop_0X_<dominio>.md` + **1 linha** na Tabela de Roteamento do `SKILL.md`.
   - Se for uma tarefa pesada de leitura massiva ou processamento em lote -> crie `subagents/<nome_snake_case>.md` definindo `Model` (`flash_lite | flash | pro`) + **1 linha** na Tabela de Auto-Spawn do `SKILL.md` (tríade canônica atual: `code_engineer.md`, `vault_librarian.md`, `vault_miner.md`).

---

**4. MATRIZ DE IMPACTO CRUZADO (TRANSAÇÃO ATÔMICA ANTI-DESSINCRONIZAÇÃO)**
Para eliminar o risco de editar um arquivo e esquecer outro dependente (*Shotgun Surgery*), toda alteração estrutural DEVE atualizar simultaneamente os seguintes arquivos:

| O Que Está Sendo Alterado? | Arquivos que DEVEM Ser Atualizados Juntos (Transação Atômica) |
| :--- | :--- |
| **Propriedade do YAML da Daily (`classDaily`)** | 1. `Central/Configs/Templates/Daily.md`<br>2. `Central/Configs/Templates/Class/classDaily.md`<br>3. `resources/daily_yaml_schema.md`<br>4. `resources/vault_schema_map.md`<br>5. `sops/sop_01_daily_rituals.md`<br>*(Nota: Verificar se alguma query DataviewJS em `Weekly.md` ou `Monthly.md` consome o campo).* |
| **Nova Classe ou Template do Vault** | 1. `Central/Configs/Templates/<Nome>.md`<br>2. `Central/Configs/Templates/Class/class<Nome>.md`<br>3. `resources/vault_schema_map.md`<br>4. `sops/sop_03_vault_crud.md` |
| **Novo SOP (`sops/sop_0X_*.md`)** | 1. Criar `sops/sop_0X_<nome>.md`<br>2. Adicionar 1 linha na Tabela de Roteamento em `SKILL.md`<br>3. Integrar pontos de chamada em SOPs acoplados |
| **Novo Subagente (`subagents/<nome>.md`)** | 1. Criar `subagents/<nome_snake_case>.md`<br>2. Adicionar 1 linha na Tabela de Auto-Spawn em `SKILL.md` |
| **Novo Script CLI (`~/.agents/scripts/`)** | 1. Criar script + `chmod +x` + symlink em `~/.local/bin/`<br>2. Adicionar 1 linha na Tabela CLI em `SKILL.md` |
| **Mudança Estrutural de Persona / Relacionamentos** | 1. `resources/cognitive_profile_template.md`<br>*(INVARIANTE: Proibido adicionar humores diários ou preferências triviais; restrito a mudanças de paradigma. Avisar no terminal).* |
| **Mudança de Tratamento Médico / Rotina Temporária** | 1. `Central/Pessoal/Cycles/Cycle 4.md` (ou Ciclo vigente)<br>2. `state/memory_hot_palace.md`<br>*(INVARIANTE: Proibido criar colunas fixas no YAML da Daily para eventos/tratamentos temporários com data de término).* |

- **Protocolo de Taxonomias Abertas e Auto-Expansão de Domínios:**
  - *Enums Estruturais vs. Taxonomias Abertas:* Enums estruturais de mecânica (`poly_mode`, `poly_depth`, `exec_work_mode`, `season`, `day_type`) são FECHADOS e exigem refatoração formal via Matriz de Impacto Cruzado para qualquer alteração. Em contrapartida, arrays de conteúdo (`poly_domains`, `bio_symptoms`, `bio_training_type`, `cog_stress_source`, `bh_temperance_breach`) são TAXONOMIAS ABERTAS.
  - *Regra de Ingestão de Novos Domínios / Hiperfocos:* Se o Usuário estudar, relatar ou praticar um domínio, sintoma ou atrito inédito, o Agente DEVE aceitar imediatamente no YAML da Daily, normalizando para `snake_case` e idioma inglês conforme o padrão existente (ex: `'astronomy'`, `'woodworking'`, `'latin'`).
  - *Regra de Promoção Canônica:* Se um termo novo aparecer por 3 dias em uma janela móvel de 14 dias (ou o Usuário formalizar como nova frente perene), o Agente adiciona o novo valor diretamente à lista canônica do `resources/daily_yaml_schema.md` e registra a promoção no log do terminal.

---

**5. PROTOCOLO DE SEGURANÇA, ROLLBACK & DEPRECIAÇÃO**
- **Snapshot de Segurança Pré-Edição:** Antes de modificar o `SKILL.md`, qualquer SOP ou script CLI, o Agente deve garantir a integridade via controle de versão (ex: commit Git local no diretório `~/.agents/skills/tyler/` com mensagem descritiva: `chore(governance): backup pre-update <target>`). Em caso de erro de sintaxe ou quebra estrutural, reverter imediatamente com `git checkout`.
- **Depreciação Controlada (Garbage Collection):** Quando um SOP ou ferramenta for descontinuada, o Agente deve:
  1. Remover o ponteiro no `SKILL.md`.
  2. Mover o arquivo para `sops/deprecated/` ou renomear com prefixo `_deprecated_`.
  3. Registrar o encerramento do protocolo em `state/today_stream.md` e no log de longo prazo.

---

**6. PADRÃO VISUAL & TEARDOWN OBRIGATÓRIO**
- **Invariante Visual:** ZERO marcadores `#` ou `##` em qualquer arquivo de `sops/`, `resources/`, `subagents/` ou `state/`. Use exclusivamente títulos em negrito (`**SEÇÃO**`), divisores `---` e texto fluido e denso.
- **Protocolo Teardown (`today_stream.md`):** Toda execução de SOP, Subagente ou alteração de governança DEVE gravar **1 linha com timestamp** em `state/today_stream.md` (`[HH:MM] [TAG] Resumo da ação`).