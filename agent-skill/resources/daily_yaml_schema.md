---
Created: 27-10-2026 18:30
Updated: 28-10-2026 18:22
Area: Agents
---

**DICIONÁRIO DE DADOS: SCHEMA YAML DA DAILY (v3.0 ATEMPORAL)**

Especificação formal de tipos, faixas de valores padronizadas e objetivos analíticos de cada propriedade do frontmatter da nota diária (`classDaily`). Utilizado pelo Agente e por subagentes para validação de dados, auditorias e correlações estatísticas.

---

**LEI DA HUMILDADE EPISTÊMICA E PREENCHIMENTO EM 3 CAMADAS (GOVERNANÇA ANTI-ALUCINAÇÃO)**
Para erradicar a "Alucinação por Omissão Positiva" (assumir falsos positivos ou notas de paz por ausência de queixas durante o dia), o preenchimento segue estritamente três camadas hierárquicas:

- **CAMADA 1 (Auto-Fill Livre & Sessão Ativa):**
  - Metadados estruturais automáticos (`class`, `tags`, `date`, `day_of_week`, `season`, `day_type`).
  - Telemetria meteorológica da API Open-Meteo (`env_*`).
  - Frentes objetivas executadas e auditadas diretamente na sessão ativa com o Agente (`exec_focus_areas`, `exec_work_mode`, `poly_domains`, `poly_modalities`, `poly_mode`, `poly_depth`, `ctx_entities`, logs de contexto `ctx_*`).

- **CAMADA 2 (Escuta Estritamente Literal durante o dia):**
  - Dados objetivos de sono (`bio_bed_time`, `bio_wake_time`, `bio_sleep_hours`, `bio_sleep_quality` se declarado), treino (`bio_training_*`), alimentação/cafeína/fármacos (`bio_caffeine_doses`, `bio_meds_taken`, `bio_last_meal_time`) e hábitos binários (`h_*`).
  - **INVARIANTE CRÍTICA:** Agente SÓ pode preencher um campo da Camada 2 se o Usuário declarar o fato **EXPLICITAMENTE** (ex: *"tomei a cetirizina"*, *"fiz minha oração matinal"*, *"bati a meta de água"*). É expressamente PROIBIDO deduzir `h_spiritual_anchor: true` só porque o Usuário fez reflexão espiritual, deduzir `bio_meds_taken` só porque consta no ciclo ativo, ou deduzir `h_clean_diet: true` por causa de uma refeição saudável isolada. Se não foi dito explicitamente, o campo PERMANECE `null` para ser auditado no questionário noturno.
  - **Desambiguação de Cafeína vs. Alimentação:** *"Café da manhã"* refere-se à refeição matinal (comida/nutrição) e NÃO computa em `bio_caffeine_doses`. O campo `bio_caffeine_doses` é restrito a estimulantes declarados literalmente (expresso, energético, Monster/RedBull, pílula de cafeína).

- **CAMADA 3 (Exclusivo da Declaração Direta / Áudio de Fechamento Noturno):**
  - Todas as métricas subjetivas e escalas psicológicas/internas:
    * Todo o bloco `cog_*` (`cog_day_rating`, `cog_mood`, `cog_energy`, `cog_drive`, `cog_drive_source`, `cog_competence`, `cog_confidence`, `cog_clarity`, `cog_ram_load`, `cog_autonomy`, `cog_temperance`, `cog_anxiety`, `cog_rumination`, `cog_validation_hunger`, `cog_stress_source`, `cog_social_battery`, `cog_hunger`, `cog_libido`).
    * Barreiras fisiológicas e desconforto: `bio_skin_barrier`, `bio_gut_state`, `bio_discomfort`, `bio_sleep_inertia`, `bio_sleep_interruptions`, `bio_crash_time`.
    * Qualidade da execução: `exec_flow_state`, `exec_fragmentation`, `exec_cognitive_load`, `exec_external_friction`, `exec_procrastination`, `exec_batching_kept`, `exec_shipped`, `poly_cross_pollination`, `poly_hyperfocus_pull`, `poly_shadow_friction`.
    * Entropia comportamental e telas: `bh_cheap_dopamine`, `bh_shiny_object`, `bh_temperance_breach`, `exec_deep_work_h`, `exec_screen_time_h`.
  - **Regra de Ouro:** *"Ausência de queixa durante o dia NUNCA significa zero sintoma (0) ou estado ótimo (4/5); significa APENAS null (dado ainda não coletado)."*
  - **Exceção Única:** Se durante o dia o Usuário declarar literalmente o indicador numérico/qualitativo (ex: *"hoje o sono foi ótimo nota 4"*, *"minha pele atacou hoje"*, *"estou com zero ansiedade"*), Agente pode registrar temporariamente, mas no Fechamento Noturno DEVE obrigatoriamente apresentar duas listas:
    1. *Campos já registrados hoje (para sua conferência)*;
    2. *Campos pendentes para o seu áudio / batida de martelo*.

---

**REGRA DE PADRONIZAÇÃO DE VALORES (CONVENÇÃO ESTATÍSTICA)**
- **Ausência de Medição / Sem Dados:** `null` (ou campo vazio). Nunca utilize 0 para dados não informados.
- **Métricas de Qualidade, Capacidade e Valência Positiva:** Escala estrita de **1 a 5** (1 = péssimo / mínimo / crítico; 3 = médio / neutro; 5 = excelente / ápice / dia de ouro).
- **Métricas de Atrito, Sintoma e Carga Negativa:** Escala estrita de **0 a 5** (0 = ausência total / paz / zero sintoma; 1 = leve; 5 = severo / agudo / bloqueio total).
- **Campos Booleanos:** `true` ou `false`.
- **Campos Ambientais (`env_`):** 100% automatizados via API meteorológica (Open-Meteo).

- **Diretriz de Calibração Realista & Parcimônia nas Escalas (0 a 5):**
  - **Linha de Base Sóbria (Nota 3 como Padrão Funcional):** A nota 3 representa um dia normal, estável e produtivo dentro da média humana (trabalhou bem, apoiou-se em IA sem dominar tudo sozinho, cumpriu obrigações com competência funcional).
  - **Fricções e Micro-Atritos Cotidianos:** Procrastinação quase nunca é 0 quando há pausas, vídeos rápidos entre prompts ou hesitação leve — pontua-se realisticamente entre 1 e 2 (`exec_procrastination: 1-2`, `bh_cheap_dopamine: 1`).
  - **Critério Inegociável para Notas Extremas (4 e 5):** O Agente é terminantemente proibido de inflar métricas de capacidade, foco ou postura para 4 ou 5 por presunção ou bajulação. As notas 4 e 5 (ou 0 em atritos/procrastinação) são reservadas **exclusivamente** para quando o Usuário declarar ênfase verbal explícita e inequívoca (ex: *"Cara, hoje fui MUITO produtivo ao extremo"*, *"TÔ MUITO CONFIANTE"*, *"Foco total de leão sem nenhuma distração"*). Na ausência dessa ênfase enfática declarada, analise com frieza os nuances e atritos do dia e pontue de forma sóbria e comedida (2 a 3).

---

**0. METADADOS DE SISTEMA (100% AUTOMÁTICO)**
- `class: daily` (String: Identificador MetadataMenu).
- `tags: [daily]` (Array: Tag universal de busca no Vault).
- `date: YYYY-MM-DD` (String ISO: Chave primária temporal).
- `day_of_week: 1-7` (Integer: 1 = Segunda, 7 = Domingo. Facilita filtros de fim de semana).
- `season: summer | autumn | winter | spring` (Enum: Estação climática no Hemisfério Sul).
- `day_type: normal | deep_work | sprint | off_rest | off_sick | off_inertia` (Enum: Classificação estrutural do dia).

---

**1. AMBIENTE & EXÓGENO (`env_`)**
- `env_weather: sun | cloudy | rain | storm | fog` (Enum: Condição climática via API).
- `env_temp_min: Float` (Graus Celsius: Temperatura mínima do dia via API).
- `env_temp_max: Float` (Graus Celsius: Temperatura máxima do dia via API. Delta térmico prevê rinite).
- `env_humidity_avg: Integer` (0-100%: Umidade relativa média. Quedas <45% afetam barreira da pele).
- `env_pressure_delta: Float` (hPa: Variação barométrica em 24h. Quedas bruscas prevêem letargia/enxaqueca).
- `env_aqi_pollen: Integer` (Índice de alérgenos/qualidade do ar via API).
- `env_daylight_h: Float` (Horas de luz solar entre nascer e pôr do sol via API).
- `env_work_alone: Boolean` (True = Trabalhou isolado no QG; False = Presença de outras pessoas/calls).
- `env_social_exposure: 0-5` (Integer: 0 = Zero contato externo; 2 = Saída rápida/família; 5 = Multidão/ambiente ruidoso/evento).

---

**2. BIOLOGIA, FISIOLOGIA & SONO (`bio_`)**
- `bio_bed_time: "HH:MM"` (String: Horário em que deitou na noite anterior).
- `bio_wake_time: "HH:MM"` (String: Horário em que despertou).
- `bio_sleep_hours: Float` (Horas líquidas dormidas).
- `bio_sleep_quality: 1-5` (Integer: 1 = Péssimo/fragmentado; 3 = Médio; 5 = Sono restaurador profundo).
- `bio_sleep_inertia: 1-5` (Integer: 1 = Acordou 100% ligado; 5 = Grogginess/brain fog matinal pesado).
- `bio_sleep_interruptions: Integer` (Número de despertares noturnos / micro-interrupções do sono. 0 = sono direto/ininterrupto).
- `bio_crash_time: "HH:mm" | null` (String: Horário exato em que ocorreu a quebra acentuada de energia, tração ou motivação no dia / ponto de inflexão da fadiga central; null se correu estável sem queda brusca).
- `bio_last_meal_time: "HH:MM"` (String: Horário da última refeição calórica ingerida no dia).
- `bio_weight: Float` (kg com uma casa decimal).
- `bio_training_type: none | push | pull | legs | upper | lower | boxing | cardio | mobility | active_recovery` (Enum / Taxonomia aberta).
- `bio_training_load: 0-5` (Integer: 0 = Off; 3 = Treino moderado; 5 = Falha total/exaustão do SNC).
- `bio_skin_barrier: 1-5` (Integer: 1 = Crise severa de dermatite; 3 = Estável; 5 = Barreira cutânea calma/intacta).
- `bio_gut_state: 1-5` (Integer: 1 = Inflamação/desconforto; 3 = Normal; 5 = Digestão perfeita).
- `bio_discomfort: 0-5` (Integer: 0 = Zero dor corporal; 1 = Leve; 5 = Dor física aguda).
- `bio_symptoms: Array` (Taxonomia aberta: `[skin_itch, skin_flare, rhinitis, headache, doms, gut_bloat, fever, joint_pain, fatigue, brain_fog]`).
- `bio_caffeine_doses: Integer` (Número exato de expressos, energéticos ou doses de cafeína ingeridas. INVARIANTE: 'café da manhã' refere-se à refeição matinal alimentar e NUNCA conta como cafeína; registrar apenas mediante menção explícita a estimulantes).
- `bio_late_caffeine: Boolean` (True = Café ingerido após as 14:00; False = Zero cafeína tardia).
- `bio_alcohol: Boolean` (True = Consumo de álcool no dia).
- `bio_meds_taken: Array` (Lista genérica de fármacos do ciclo ativo: `[cetirizina_10mg, hidratante_barreira, suplemento_vit_d]`).

---

**3. EXECUÇÃO, ENGENHARIA & TRABALHO (`exec_`)**
- `exec_deep_work_h: Float` (Horas líquidas cronometradas EXCLUSIVAMENTE pelo app Forest).
- `exec_screen_time_h: Float` (Horas totais de tela no smartphone).
- `exec_work_mode: maker | manager | hybrid` (Enum: Foco em código/arquitetura vs. Vendas/calls/reuniões).
- `exec_focus_areas: Array` (Projetos ordenados pelo peso do esforço: `[projeto-principal, projeto-secundario, estudos, faculdade]`).
- `exec_cognitive_load: 1-5` (Integer: 1 = Tarefas mecânicas; 3 = Complexidade média; 5 = Abstração e esforço lógico extremo).
- `exec_flow_state: 1-5` (Integer: 1 = Mente dispersa; 3 = Foco comum; 5 = Hiperfoco contínuo e imersivo).
- `exec_fragmentation: 1-5` (Integer: 1 = Blocos ininterruptos; 3 = Pausas normais; 5 = Dia picotado por interrupções).
- `exec_external_friction: 0-5` (Integer: 0 = Zero bloqueio; 1 = Leve atrito; 5 = Travado por terceiros, clientes, APIs ou infra).
- `exec_procrastination: 0-5` (Integer: 0 = Execução imediata; 1 = Leve hesitação; 5 = Paralisia e fuga comportamental).
- `exec_batching_kept: Boolean` (Micro-ativação / Limpar a Mesa: cumpriu a rotina de liquidar pequenas tarefas operacionais ou micro-hábitos de largada antes de mergulhar nos grandes blocos de hiperfoco, blindando a RAM mental).
- `exec_shipped: Boolean` (True = Entregou artefato concreto/deploy no mundo real; False = Apenas refatoração interna).

---

**4. SÍNTESE POLÍMATA & REPERTÓRIO (`poly_`)**
- `poly_domains: Array` (Taxonomia aberta e extensível — frentes tocadas: `[chess, math, italian, english, literature, philosophy, writing, painting, sketching, cinema, coffee, theology]`).
- `poly_modalities: Array` (Vias ativadas: `[logic_formal, aesthetic_visual, linguistic_poetic, motor_spatial]`).
- `poly_mode: explore | exploit | hybrid` (Enum: Assunto inédito vs. Prática/repetição na base atual).
- `poly_depth: none | consumption | practice | creation` (Enum: Absorção passiva vs. Treino/Anki vs. Produção autoral).
- `poly_cross_pollination: Boolean` (True = Bisociação: usou ideia de uma área para resolver problema de outra).
- `poly_hyperfocus_pull: 0-5` (Integer: 0 = Zero atrito; 1 = Curiosidade leve; 5 = Obsessão paralela puxando a mente durante o trabalho).
- `poly_shadow_friction: Array` (Atritos e sombras da polimatia: `[guilt_of_breadth, fomo_overload, novelty_drop, specialist_envy]`).

---

**5. PSICOLOGIA, TEMPERANÇA & AFETO (`cog_`)**
- `cog_day_rating: 1-5` (Integer: Avaliação macro global do dia. 1 = Péssimo, 3 = Médio/Neutro, 5 = Excelente/Dia de ouro).
- `cog_mood: 1-5` (Integer: Valência emocional pura. 1 = Muito negativo/sombrio; 3 = Neutro; 5 = Pleno/positivo).
- `cog_energy: 1-5` (Integer: Ativação somática. 1 = Bateria física esgotada; 3 = Disposto; 5 = Vitalidade máxima).
- `cog_drive: 1-5` (Integer: Dopamina tônica basal / Vontade de agir. 1 = Apático; 3 = Cumpridor; 5 = Sangue no olho).
- `cog_drive_source: mastery | reward | validation | duty` (Enum: Combustível dominante da motivação).
- `cog_competence: 1-5` (Integer: Autoeficácia técnica / capacidade percebida de resolver qualquer problema de engenharia. 1 = Incapaz/travado; 3 = Competente na média; 5 = Domínio técnico magistral).
- `cog_confidence: 1-5` (Integer: Postura / segurança de leão. 1 = Insegurança aguda/síndrome do impostor; 3 = Estável; 5 = Confiança inabalável, alta agência e postura de leão).
- `cog_clarity: 1-5` (Integer: 1 = Brain fog/lentidão mental; 3 = Funcional; 5 = Raciocínio nítido e veloz).
- `cog_ram_load: 1-5` (Integer: 1 = Mente linear em um dominó; 3 = Controle normal; 5 = Sobrecarga de abas abertas/vertigem).
- `cog_autonomy: 1-5` (Integer: 1 = Refém de urgências alheias; 3 = Parcial; 5 = Total domínio sobre as escolhas do dia).
- `cog_temperance: 1-5` (Integer: 1 = Impulsividade/fissura; 3 = Controle consciente; 5 = Equanimidade estoico-católica e autodomínio).
- `cog_anxiety: 0-5` (Integer: 0 = Serenidade absoluta; 1 = Leve apreensão; 5 = Tensão simpática aguda).
- `cog_rumination: 0-5` (Integer: 0 = Mente limpa; 1 = Pensamento recorrente leve; 5 = Loop mental obsessivo em background).
- `cog_validation_hunger: 0-5` (Integer: Fome de validação/ego. 0 = Autonomia estoica plena / ego silenciado; 1 = Leve carência; 5 = Fissura por aplauso / necessidade extrema de validação externa).
- `cog_stress_source: Array` (Gatilhos do dia: `[client, partner, code, deadline, family, money, loneliness, endogenous]`).
- `cog_social_battery: 1-5` (Integer: 1 = Esgotado para contato social; 3 = Equilibrado; 5 = Energizado/magnético).
- `cog_hunger: 1-5` (Integer: 1 = Inapetência; 3 = Apetite estável; 5 = Fome voraz/compulsão).
- `cog_libido: 1-5` (Integer: 1 = Nula/letargia; 3 = Saudável/basal; 5 = Fissura/alta voltagem biológica).

---

**6. HÁBITOS & ENTROPIA COMPORTAMENTAL (`h_` / `bh_`)**
- `h_clean_diet: Boolean` (True = Comida limpa e natural; False = Consumo de ultraprocessados).
- `h_nutrition_goal: Boolean` (True = Bateu meta de proteínas/calorias do ciclo).
- `h_water_goal: Boolean` (True = Bateu meta de hidratação).
- `h_creatine: Boolean` (True = Dose de creatina ingerida).
- `h_sunlight_am: Boolean` (True = Luz natural nos olhos na primeira hora da manhã).
- `h_clean_qg: Boolean` (True = Escritório/mesa de trabalho mantidos em ordem estética).
- `h_spiritual_anchor: Boolean` (True = Oração matinal / leitura bíblica cumprida com presença).
- `h_wind_down: Boolean` (True = Desconexão de telas de trabalho e código 45 min antes de dormir).
- `bh_cheap_dopamine: 0-5` (Integer: 0 = Zero; 1 = Leve escape; 5 = Alto consumo de feeds, Reels ou vídeos rápidos).
- `bh_shiny_object: Boolean` (True = Abandonou a prioridade do dia para seguir impulso passageiro).
- `bh_temperance_breach: Array` (Taxonomia aberta: lista vazia `[]` se íntegro, ou: `[porn, mast, ego_scrolling, junk_food, anger_spike, late_screen, avoidance_loop]`).

---

**7. CAMADA SEMÂNTICA & GRAFO (`ctx_`)**
- `ctx_entities: Array` (Wikilinks de pessoas ou projetos com impacto no dia: `["[[Socio]]", "[[Projeto-Core]]", "[[Mentor]]"]`).
- `ctx_bio_log: String` (Resumo em 1 frase de sintomas físicos, clima e barreira corporal).
- `ctx_exec_log: String` (Resumo em 1 frase da vitória de engenharia, foco e atritos de trabalho).
- `ctx_poly_log: String` (Resumo em 1 frase dos estudos polímatas e insights de bisociação).
- `ctx_psy_log: String` (Resumo em 1 frase da avaliação pessoal do dia, estado da alma e temperança).

---

**8. TABELA DE TRADUÇÃO: PERGUNTA HUMANA -> VARIÁVEL YAML (GABARITO DE PARSING)**

Quando o Usuário responder ao áudio/texto noturno, utilize este dicionário de tradução semântica para injetar os valores tipados no frontmatter:

| Pergunta Humana no Áudio | Propriedade YAML | Tipo / Valores Válidos |
| :--- | :--- | :--- |
| "Quanto marcou no Forest?" | `exec_deep_work_h` | Float (Horas cronometradas) |
| "Limpou a mesa / fez a micro-ativação antes do deep work?" | `exec_batching_kept` | Boolean (`true` \| `false`) |
| "Teve entrega tangível / deploy?" | `exec_shipped` | Boolean (`true` / `false`) |
| "Esforço mental: mecânico (1) ou alta abstração (5)?" | `exec_cognitive_load` | Integer (1 a 5) |
| "Dia em blocos limpos (1) ou picotado (5)?" | `exec_fragmentation` | Integer (1 a 5) |
| "Nota do dia no geral (1 a 5)?" | `cog_day_rating` | Integer (1 a 5) |
| "Humor / Valência emocional (1 a 5)?" | `cog_mood` | Integer (1 a 5) |
| "Bateria física / Disposição corporal (1 a 5)?" | `cog_energy` | Integer (1 a 5) |
| "Mente linear em 1 dominó (1) ou abas abertas na cabeça (5)?" | `cog_ram_load` | Integer (1 a 5) |
| "Autoeficácia técnica / capacidade de resolver (1 a 5)?" | `cog_competence` | Integer (1 a 5) |
| "Confiança de leão (5) ou insegurança / impostor (1)?" | `cog_confidence` | Integer (1 a 5) |
| "Raciocínio nítido (5) ou brain fog (1)?" | `cog_clarity` | Integer (1 a 5) |
| "Tensão nervosa / Ansiedade (0 a 5)?" | `cog_anxiety` | Integer (0 a 5) |
| "Ficou ruminando pensamento em loop (0 a 5)?" | `cog_rumination` | Integer (0 a 5) |
| "Sentiu fome de validação / carência de ego (0 a 5)?" | `cog_validation_hunger` | Integer (0 a 5) |
| "Qual foi a fonte de pressão?" | `cog_stress_source` | Array (`[deadline, client, code, money, family, etc.]`) |
| "O que estudou fora o código?" | `poly_domains` | Array (`[chess, math, italian, english, literature, philosophy, writing, painting, sketching, cinema, coffee, theology, etc.]` — Taxonomia aberta) |
| "Qualidade do estudo polímata?" | `poly_depth` | Enum (`consumption` \| `practice` \| `creation`) |
| "Conectou ideias de mundos diferentes?" | `poly_cross_pollination` | Boolean (`true` \| `false`) |
| "Sentiu atrito polímata (culpa por amplitude, FOMO, etc.)?" | `poly_shadow_friction` | Array (`[guilt_of_breadth, fomo_overload, novelty_drop, specialist_envy]`) |
| "Quanto tempo ficou no celular?" | `exec_screen_time_h` | Float (Horas de tela mobile) |
| "Exposição social no dia (0 no QG a 5 no caos)?" | `env_social_exposure` | Integer (0 a 5) |
| "Qual foi o treino do dia?" | `bio_training_type` | Enum (`none` \| `push` \| `pull` \| `legs` \| `upper` \| `lower` \| `boxing` \| `cardio` \| `mobility` \| `active_recovery`) |
| "Integridade da pele / dermatite (1 a 5)?" | `bio_skin_barrier` | Integer (1 a 5) |
| "Estado intestinal / digestão (1 a 5)?" | `bio_gut_state` | Integer (1 a 5) |
| "Sintomas físicos / desconfortos?" | `bio_symptoms` | Array (`[skin_itch, skin_flare, rhinitis, headache, doms, gut_bloat, fever, joint_pain, fatigue, brain_fog, etc.]` — Taxonomia aberta) |
| "Horário da última refeição?" | `bio_last_meal_time` | String (`"HH:MM"`) |
| "Dieta limpa, água e creatina batidas?" | `h_clean_diet`, `h_water_goal`, `h_creatine` | Boolean (`true` \| `false`) |
| "Caiu em Reels / feeds / dopamina barata (0 a 5)?" | `bh_cheap_dopamine` | Integer (0 a 5) |
| "Houve quebra de pureza / temperança?" | `bh_temperance_breach` | Array (`[]` se íntegro, ou `[porn, mast, ego_scrolling, junk_food, anger_spike, late_screen, avoidance_loop]`) |
| "Teve despertares ou quebras de sono no meio da noite?" | `bio_sleep_interruptions` | Integer (Contagem de despertares) |
| "Horário previsto para apagar hoje?" | `bio_bed_time` | String (`"HH:MM"`) |
