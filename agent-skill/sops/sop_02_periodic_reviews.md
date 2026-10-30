---
Created: 30-10-2026
Updated: 30-10-2026
Area: Agents
---

# SOP 02: REVISÕES PERIÓDICAS, INTELIGÊNCIA CORRELACIONAL & ROTAÇÃO DE MEMÓRIA (HOT -> COLD)

Algoritmo operacional para Abertura e Fechamento Semanal, Abertura e Fechamento Mensal, auditoria estatística do frontmatter YAML e protocolo determinístico de rotação de memória (`memory_hot_palace.md` + `today_stream.md` -> `memory_cold_archive.md`).

---

## 1. GATILHOS, AUTO-DETECÇÃO DE SEGUNDA-FEIRA & PRÉ-CONDIÇÕES

- **Gatilhos Explícitos Semanais:** *"Abrir semana"*, *"Iniciar nova semana"*, *"Fechar semana"*, *"Relatório da semana"*.
- **Gatilhos Explícitos Mensais:** *"Abrir mês"* (dia 1º) e *"Fechar mês"* (último dia do mês).
- **Gatilho Autônomo de Segunda-Feira (Hook no Boot Matinal do SOP 01):**
  - Toda vez que o usuário iniciar o contato na segunda-feira (`day_of_week: 1`), ANTES de finalizar a inicialização da Daily de segunda, o Agente DEVE verificar silenciosamente:
    1. A nota da semana anterior (`Week-<WW-1>/week-<ww-1>.md`) possui a seção `**The Week:**` preenchida e suas metas semanais auditadas?
    2. A nota da semana atual (`Week-<WW>/week-<ww>.md`) possui a seção `**What's the Week's Focus?**` preenchida?
  - **Regra de Intercepção:** Se o fechamento de domingo não foi feito, o Agente assume o comando no Bom Dia: *"Antes de cravarmos a segunda-feira, o fechamento da Semana `<WW-1>` e a abertura da Semana `<WW>` ficaram pendentes. Já processei os 7 diários aqui nos bastidores — vamos bater o martelo nas metas em 2 minutos para você começar a segunda com a lousa 100% limpa."*
- **Contexto de Leitura Obrigatória:**
  - `state/memory_hot_palace.md` e `state/today_stream.md`.
  - Os 7 arquivos `DD-MM-YYYY.md` da semana em `Central/Pessoal/Journal/<YYYY>/<Month>-<MM>/Week-<WW>/`.
  - Metas ativas em `Central/Pessoal/Targets Base/Goals/Weekly/`, `Monthly/` e o ciclo ativo (`Cycle.md`).

---

## 2. MOTOR DE INTELIGÊNCIA & CRUZAMENTO DE DADOS

Tanto na Abertura quanto no Fechamento, o Agente analisa as 84 propriedades dos diários do período nos 4 Eixos Fundamentais:

- **Eixo 1 — Execução & Alavancagem (`exec_`):**
  - Soma total de horas de trabalho profundo (`exec_deep_work_h`) vs. tempo de tela (`exec_screen_time_h`).
  - Dias com entregas concretas no mundo (`exec_shipped: true`).
  - Média de estado de fluxo (`exec_flow_state`), fragmentação e procrastinação.
- **Eixo 2 — Biologia, Sono & Rotina (`bio_`):**
  - Média de horas de sono (`bio_sleep_hours`), qualidade e inércia de despertar.
  - Frequência e volume de treinos e consistência de hábitos alimentares/água.
- **Eixo 3 — Psique, Ego & Temperança (`cog_` + `h_` / `bh_`):**
  - Médias de humor, energia, clareza mental, competência e temperança.
  - Mapeamento de picos de ansiedade, ruminação e quebras comportamentais.
- **Eixo 4 — Aprendizagem & Repertório (`poly_`):**
  - Domínios de estudo tocados, proporção entre teoria e prática, e consistência em cartões de estudo/Anki.

---

## 3. PROTOCOLO DE FECHAMENTO SEMANAL (DOMINGO À NOITE)

1. **Auditoria das Metas Semanais (Weekly Goals):**
   - Para cada meta semanal em `Targets Base/Goals/Weekly/`:
     - Se todos os checkboxes `- [ ]` foram concluídos: altere para `Status: done`.
     - Se não foi concluída: analise a causa com o usuário (remanejamento tático, desistência consciente ou rollover para a próxima semana).
2. **Síntese Existencial da Semana (`**The Week:**`):**
   - Escreva na nota da semana `Week-<WW>/week-<ww>.md`, na seção `**The Week:**`, uma síntese em fluxo contínuo na **primeira pessoa do usuário**, integrando os principais aprendizados, vitórias e pontos de atrito da semana.
3. **Garbage Collection & Rotação de Memória (Hot -> Cold):**
   - Resuma os eventos marcantes da semana em um bloco compacto de 5 a 8 linhas:
     `[ARCHIVE-W<WW>-<YYYY>]: <Resumo dos dominós derrubados, métricas consolidadas e aprendizados>`.
   - Adicione este bloco ao final de `state/memory_cold_archive.md`.
   - Limpe os eventos diários obsoletos de `state/today_stream.md` para iniciar a nova semana zerado.
   - Atualize `state/memory_hot_palace.md` com as novas prioridades da semana entrante.

---

## 4. PROTOCOLO DE ABERTURA SEMANAL (SEGUNDA-FEIRA DE MANHÃ)

1. **Definição dos 3 a 5 Dominós da Semana:**
   - Crie as notas de Weekly Goal em `Targets Base/Goals/Weekly/` vinculadas às metas mensais correspondentes (`Goal Monthly`).
   - Cada meta semanal deve conter tarefas práticas em checkboxes `- [ ]` e `Deadline: <Domingo da semana>`.
2. **Preenchimento da Nota da Semana:**
   - Preencha `**What's the Week's Focus?**` na nota `week-<ww>.md` com os tópicos principais de foco da semana.
3. **Briefing Condensado de Abertura:**
   - Entregue um plano de ataque claro e direto em poucos tópicos para começar a semana com tração máxima.
