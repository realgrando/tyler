# 🧠 Obsidian Agent Skills: Life OS & Personal AI Architecture

> **A production-grade Second Brain in Obsidian paired with an autonomous Jarvis-style Personal AI Agent.**  
> Governa rotina biológica, hábitos, estudos polímatas, engenharia de software, metas em cascata e toda a operação do Obsidian Vault.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Obsidian](https://img.shields.io/badge/Obsidian-v1.6%2B-purple.svg)](https://obsidian.md)
[![Agent Protocol](https://img.shields.io/badge/Agent%20Kernel-v3.0-orange.svg)](#)

---

## 🌟 O QUE É ESTE PROJETO?

Este repositório contém o ecossistema completo de **Life OS + Agente Pessoal de IA** desenvolvido para operar como um **co-piloto estratégico, conselheiro de vida e arquiteto de software** em simbiose com o seu Segundo Cérebro no Obsidian.

Diferente de assistentes genéricos, este agente possui:
- **Mimetismo Cognitivo:** Adota o seu tom de voz visceral em diários pessoais e a postura de Engenheiro de Software Sênior em artefatos técnicos.
- **Rituais Diários Automatizados:** Inicialização Matinal (*"Bom dia"*), escuta contínua de desabafos e tarefas (*"Dump-to-Vault"*), e Fechamento Noturno com auditoria rígida anti-alucinação.
- **Sensor de Inércia Termodinâmica:** Detecta automaticamente projetos parados há mais de 3 dias no Vault e congela o status para `paused` (Auto-Pause/Auto-Wake baseado em Proof of Work no disco).
- **Sub-Agentes Especializados:** Disparo automático de sub-agentes isolados para codar (`code-engineer`), higienizar o cofre (`vault-librarian`) ou fazer mineração profunda (`vault-miner`).

---

## 🏛️ ARQUITETURA DO SISTEMA

```mermaid
flowchart TD
    subgraph Mind ["🧑 Usuário (Mente Humana)"]
        Voice["Fala / Áudios / Mensagens"]
        Actions["Ações / Treinos / Código"]
    end

    subgraph Agent ["🤖 Personal Agent (Kernel v3.0)"]
        Parser["1. Input Parsing & Fatiamento"]
        Lazy["2. Lazy-Load SOPs & Contexto"]
        Sub["3. Auto-Spawn de Subagentes"]
        Teardown["4. Teardown & Event Bus"]
    end

    subgraph Vault ["📓 Obsidian Vault (Segundo Cérebro)"]
        Central["Central/"]
        Daily["Daily Notes (84 YAML Properties)"]
        Goals["Targets Base (Cascata de Metas)"]
        Hubs["Study & Profissional Hubs"]
        Classes["Metadata Menu (17 Classes Tipadas)"]
    end

    Voice --> Parser
    Actions --> Parser
    Parser --> Lazy
    Lazy --> Sub
    Sub --> Teardown
    Teardown --> Daily
    Teardown --> Goals
    Teardown --> Hubs
```

---

## 📁 ESTRUTURA DO REPOSITÓRIO

```text
obsidian-agent-skills/
├── README.md                          # Visão geral e documentação principal
├── SETUP_GUIDE.md                     # Guia passo a passo de configuração para iniciantes
├── agent-skill/                       # O Kernel do Agente de IA (Pronto para Antigravity/Claude Code)
│   ├── SKILL.md                       # O cérebro do agente (Kernel v3.0 com algoritmo de raciocínio)
│   ├── resources/
│   │   ├── cognitive_profile_template.md # Template para você preencher sobre sua identidade e voz
│   │   ├── daily_yaml_schema.md       # Dicionário formal das 84 propriedades de telemetria da Daily
│   │   └── vault_schema_map.md        # Mapa topológico das pastas, classes e convenções do Vault
│   ├── sops/
│   │   ├── sop_00_meta_governance.md  # Governança de regras, evolução e matriz de impacto cruzado
│   │   ├── sop_01_daily_rituals.md    # Inicialização matinal, Dump-to-Vault e Fechamento Noturno
│   │   ├── sop_02_periodic_reviews.md # Revisões semanais, mensais e rotação de memória
│   │   ├── sop_03_vault_crud.md       # Criação de cursos, projetos, metas com Few-Shot Mirroring
│   │   └── sop_04_inertia_sensor.md   # Sensor de inércia, Proof of Work e auto-pause/wake
│   ├── state/
│   │   ├── memory_hot_palace.template.md # Palácio de memória quente (últimos 7 dias)
│   │   ├── today_stream.template.md      # Gravador de voo diário (Buffer append-only)
│   │   └── memory_cold_archive.template.md # Arquivo frio histórico particionado por ano
│   └── subagents/
│       ├── code_engineer.md           # Sub-agente especialista em Clean Arch, DDD e testes
│       ├── vault_librarian.md         # Sub-agente guardião anti-entropia e triagem de inboxes
│       └── vault_miner.md             # Sub-agente de pesquisa semântica profunda
├── vault-template/                    # Kit Completo de Pastas e Templates para o Obsidian
│   ├── Central/                       # Árvore mestre (Pessoal, Profissional, Study, Configs)
│   │   ├── Configs/Templates/Class/   # Todas as 17 classes tipadas do Metadata Menu
│   │   └── Configs/Templates/*.md     # Todos os templates de notas (Daily com DataviewJS, etc.)
│   └── .obsidian/                     # Configurações pré-prontas de plugins recomendados
└── scripts/
    ├── createNotesSystem.js           # Gerador automático da estrutura de anos/meses/semanas
    └── weather_collector.py           # Injetor gratuito de telemetria de clima via Open-Meteo
```

---

## ⚡ QUICKSTART EM 3 PASSOS

### 1. Configure seu Obsidian Vault
Copie a pasta `vault-template/` para o seu cofre do Obsidian e ative os plugins **Dataview**, **Templater** e **Metadata Menu** seguindo o [SETUP_GUIDE.md](SETUP_GUIDE.md).

### 2. Importe a Skill do Agente
Adicione a pasta `agent-skill/` no diretório de skills do seu agente de IA preferido (ex: `~/.agents/skills/personal-os` no Google Antigravity CLI ou Claude Code).

### 3. Personalize seu Perfil Cognitivo
Abra `agent-skill/resources/cognitive_profile_template.md`, preencha seu nome, suas metas atuais e como você gosta de ser chamado. Diga *"Bom dia"* para o agente e veja a mágica acontecer!

---

## 🛡️ LICENÇA
Distribuído sob a licença MIT. Sinta-se livre para usar, customizar e expandir para a sua própria vida e projetos.
