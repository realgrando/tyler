---
Area: Agents
---

# Schema YAML da Daily (MARK I — Base)

Estrutura inicial do frontmatter da nota diária (`classDaily`) usada no MARK I para registrar o essencial do dia sem fricção.

## Campos Base (MARK I)
- **Sistema:** `Class: classDaily`, `Parent: "[[sprint-XX]]"`, `date: YYYY-MM-DD`, `tags: [daily]`
- **Sono & Energia:** `sleep_hours` (Float), `sleep_quality` (1–5), `energy` (1–5)
- **Treino:** `training_type` (`upper | lower | cardio | boxing | rest`), `training_done` (`true | false`)
- **Execução:** `deep_work_h` (Float), `screen_time_h` (Float), `day_rating` (1–5)
- **Hábitos simples:** `clean_diet` (Bool), `water_goal` (Bool), `reading` (Bool)
- **Contexto:** `mood` (1–5), `focus_areas` (Array de links/tópicos)

## Regras de Preenchimento (MARK I)
1. **Sem chute:** se o usuário não declarou o dado, o campo fica vazio/`null` até o fechamento noturno.
2. **Escala realista (1–5):** `3` é um dia normal e funcional; `4–5` apenas quando houver destaque explícito.
3. **Diário fluido:** o corpo da nota (`Write away:` e `The Day (AI):`) captura a narrativa livre do dia conectada via `[[wikilinks]]`.
