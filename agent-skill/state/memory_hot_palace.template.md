---
Created: 30-10-2026
Updated: 30-10-2026
Area: Agents
---

# PALÁCIO DE MEMÓRIA QUENTE (HOT STATE MACHINE v3.0)

Base de estado operacional ativo do Agente (< 6 KB / máx 180 linhas). Retém o ciclo vigente, as prioridades da semana ativa e a janela móvel dos últimos 7 dias. Logs anteriores de longo prazo vivem em `memory_cold_archive.md`.

---

## 1. CONTEXTO DE ROTINA, BIOLOGIA & DISCIPLINA ATIVA
- **Ciclo Vigente**: `[[Cycle 1]]` (Janela de foco: ex. 06:30 às 22:30)
- **Estrutura de Blocos**: Hard Work (manhã), Smart Work (tarde), Estudos (fim de tarde)
- **Grade de Treino Ativa**: [Ex: Musculação ABC, Corrida, Treino Funcional]
- **Pilares Inegociáveis**: Dieta limpa, hidratação (3L+), leitura diária, streak de estudos, shutdown noturno às 22:30
- **Estratégia de Telas**: Redução para tempo de tela no celular <= 2h/dia
- **Ponto de Inflexão Biológica**: [Horário mapeado em que a energia costuma cair no pós-almoço ou fim da tarde]
- **Período Corrente**: Semana WW / Mês YYYY

---

## 2. CONTEXTO PROFISSIONAL EM TRAÇÃO (SEMANA ATIVA)
- **Venture / Trabalho Principal**: `[[NomeDaEmpresa]]` — [Objetivo principal de receita ou entrega]
- **Projetos Ativos (Status: in_progress)**: `[[Projeto 1]]` | `[[Projeto 2]]`
- **Ventures em Pausa (Status: paused)**: `[[Projeto Congelado]]` (foco total na frente principal)
- **Dominós Táticos da Semana (Top 3 Prioridades)**:
  1. `[Meta Semanal 1]`: [Entregável claro até domingo].
  2. `[Meta Semanal 2]`: [Entregável claro até domingo].
  3. `[Meta Semanal 3]`: [Entregável claro até domingo].

---

## 3. CONTEXTO DE ESTUDOS & APRENDIZAGEM
- **Formação / Graduação / Especialização**: `[[NomeDaArea]]` — Status: in_progress
- **Cursos Técnicos Ativos**: `[[NomeDoCurso]]`
- **Leitura em Andamento**: `[[NomeDoLivro]]` — Status: in_progress
- **Revisão Ativa**: Cartões do Anki / Flashcards

---

## 4. HISTÓRICO CONSOLIDADO (PONTEIROS DO ARQUIVO FRIO)
- **[ARCHIVE-W01-YYYY]**: [Resumo dos marcos da primeira semana].
- Logs detalhados de semanas anteriores vivem em `state/memory_cold_archive.md`.

---

## 5. JANELA MÓVEL DA SEMANA ATIVA
- **Segunda-feira**: [Resumo dos blocos de trabalho, treino e estado].
- **Terça-feira**: [Resumo dos blocos de trabalho, treino e estado].
- **Quarta-feira**: [Resumo dos blocos de trabalho, treino e estado].
- **Quinta-feira**: [Resumo dos blocos de trabalho, treino e estado].
- **Sexta-feira**: [Resumo dos blocos de trabalho, treino e estado].
- **Sábado**: [Resumo dos blocos de trabalho, treino e estado].
- **Domingo**: [Fechamento da semana e preparação para a próxima].
