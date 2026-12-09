"""
core/config.py — Constantes Globais, Caminhos do Ecossistema e Mapas do Vault v5.0
==================================================================================
Centraliza todos os diretórios do Obsidian Vault, caminhos de estado do Tyler,
coordenadas geográficas de Local e mapeamento de classes para pastas físicas.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, List

# ---------------------------------------------------------------------------
# 1. CAMINHOS BASE DO ECOSSISTEMA
# ---------------------------------------------------------------------------
HOME_DIR: Path = Path.home()
VAULT_ROOT: Path = HOME_DIR / "Documentos" / "Obsidian Vault"
CENTRAL_DIR: Path = VAULT_ROOT / "Central"

CLASSES_DIR: Path = CENTRAL_DIR / "Configs" / "Classes"
TEMPLATES_DIR: Path = CENTRAL_DIR / "Configs" / "Templates"
SCRIPTS_DIR: Path = CENTRAL_DIR / "Configs" / "Scripts"
KINETIC_ENGINE_SCRIPT: Path = SCRIPTS_DIR / "vault_kinetic_engine.py"

SKILL_ROOT: Path = HOME_DIR / ".agents" / "skills" / "tyler"
STATE_DIR: Path = SKILL_ROOT / "state"
RESOURCES_DIR: Path = SKILL_ROOT / "resources"
SOPS_DIR: Path = SKILL_ROOT / "sops"
SUBAGENTS_DIR: Path = SKILL_ROOT / "subagents"

SQLITE_DB_PATH: Path = STATE_DIR / "tyler_memory.db"
TODAY_STREAM_PATH: Path = STATE_DIR / "today_stream.md"
HOT_PALACE_PATH: Path = STATE_DIR / "memory_hot_palace.md"
COLD_ARCHIVE_PATH: Path = STATE_DIR / "memory_cold_archive_2026.md"

LOCAL_BIN_DIR: Path = HOME_DIR / ".local" / "bin"
ANKI_DB_PATH: Path = HOME_DIR / ".local" / "share" / "Anki2" / "User 1" / "collection.anki2"
CODE_WORKSPACE_DIR: Path = HOME_DIR / "Documentos" / "Code"

# ---------------------------------------------------------------------------
# 2. COORDENADAS METEOROLÓGICAS (CONFIGURÁVEL VIA ENV)
# ---------------------------------------------------------------------------
DEFAULT_LAT: float = float(os.getenv("TYLER_LAT", "-23.5505"))
DEFAULT_LON: float = float(os.getenv("TYLER_LON", "-46.6333"))
TIMEZONE: str = os.getenv("TYLER_TIMEZONE", "America/Sao_Paulo")
TIMEZONE_URL: str = "America%2FSao_Paulo"

# ---------------------------------------------------------------------------
# 3. MAPEAMENTO DE CLASSES -> PASTAS FÍSICAS E TEMPLATES CANÔNICOS
# ---------------------------------------------------------------------------
CLASS_FOLDER_MAP: Dict[str, Path] = {
    "classHub": CENTRAL_DIR / "Hubs",
    "classVenture": CENTRAL_DIR / "Professional" / "Ventures",
    "classProject": CENTRAL_DIR / "Professional" / "Projects",
    "classDoc": CENTRAL_DIR / "Professional" / "Docs",
    "classSubject": CENTRAL_DIR / "Study" / "Subjects",
    "classBook": CENTRAL_DIR / "Study" / "Sources" / "Books",
    "classCourse": CENTRAL_DIR / "Study" / "Sources" / "Courses",
    "classMovie": CENTRAL_DIR / "Study" / "Sources" / "Movies",
    "classLiterature": CENTRAL_DIR / "Study" / "Literature",
    "classZettel": CENTRAL_DIR / "Study" / "Knowledge",
    "classPerson": CENTRAL_DIR / "Study" / "People",
    "classProduction": CENTRAL_DIR / "Studio" / "Productions",
    "classSwipe": CENTRAL_DIR / "Studio" / "Swipes",
    "classCycle": CENTRAL_DIR / "Personal" / "Cycles",
    "classGoal": CENTRAL_DIR / "Personal" / "Targets",
    "classMetric": CENTRAL_DIR / "Personal" / "Targets",
    "classThought": CENTRAL_DIR / "Personal" / "Thoughts",
}

CLASS_TEMPLATE_MAP: Dict[str, str] = {
    "classVenture": "Venture.md",
    "classProject": "Project.md",
    "classDoc": "Doc.md",
    "classSubject": "Subject.md",
    "classBook": "Book.md",
    "classCourse": "Course.md",
    "classMovie": "Movie.md",
    "classLiterature": "Literature.md",
    "classZettel": "Zettel.md",
    "classPerson": "Person.md",
    "classProduction": "Production.md",
    "classSwipe": "Swipe.md",
    "classCycle": "Cycle.md",
    "classGoal": "Goal.md",
    "classMetric": "Metric.md",
    "classThought": "Thought.md",
    "classDaily": "Daily.md",
}

CLASS_NOTE_MARKER: Dict[str, str] = {
    "classVenture": "**Venture Note:**",
    "classProject": "**Project Note:**",
    "classDoc": "**Doc Note:**",
    "classSubject": "**Subject Note:**",
    "classBook": "**Book Note:**",
    "classCourse": "**Course Note:**",
    "classMovie": "**Movie Note:**",
    "classLiterature": "**Literature Note:**",
    "classZettel": "**Zettel Note:**",
    "classPerson": "**Person Note:**",
    "classProduction": "**Production Note:**",
    "classSwipe": "**Swipe Note:**",
    "classCycle": "**Cycle Note:**",
    "classGoal": "**Goal Note:**",
    "classMetric": "**Metric Note:**",
    "classThought": "**Thought Note:**",
}

# Categorias válidas para ingestão no banco SQLite day_events
VALID_EVENT_CATEGORIES: List[str] = [
    "work",
    "study",
    "bio",
    "thought",
    "temperance",
    "studio",
    "system",
]

# Meses em inglês usados na estrutura Central/Personal/Journal/YYYY/MM-MonthName/
MONTH_NAMES_EN: Dict[int, str] = {
    1: "01-January",
    2: "02-February",
    3: "03-March",
    4: "04-April",
    5: "05-May",
    6: "06-June",
    7: "07-July",
    8: "08-August",
    9: "09-September",
    10: "10-October",
    11: "11-November",
    12: "12-December",
}

# Campos obrigatórios da Daily auditados no tyler-core shutdown
MANDATORY_DAILY_FIELDS: Dict[str, List[str]] = {
    "bio_sleep_weight": [
        "bio_bed_time",
        "bio_wake_time",
        "bio_sleep_hours",
        "bio_sleep_quality",
        "bio_sleep_inertia",
        "bio_sleep_interruptions",
        "bio_crash_time",
        "bio_weight",
        "bio_last_meal_time",
        "bio_meds_taken",
    ],
    "bio_training_health": [
        "bio_training_type",
        "bio_training_load",
        "bio_skin_barrier",
        "bio_gut_state",
        "bio_discomfort",
        "bio_symptoms",
        "bio_caffeine_doses",
        "bio_late_caffeine",
        "bio_alcohol",
    ],
    "execution": [
        "exec_deep_work_h",
        "exec_screen_time_h",
        "exec_work_mode",
        "exec_focus_areas",
        "exec_cognitive_load",
        "exec_flow_state",
        "exec_fragmentation",
        "exec_external_friction",
        "exec_procrastination",
        "exec_batching_kept",
        "exec_shipped",
        "exec_leverage",
    ],
    "polymathy": [
        "poly_domains",
        "poly_modalities",
        "poly_mode",
        "poly_depth",
        "poly_cross_pollination",
        "poly_hyperfocus_pull",
        "poly_shadow_friction",
    ],
    "cognition_temperance": [
        "cog_day_rating",
        "cog_mood",
        "cog_energy",
        "cog_drive",
        "cog_drive_source",
        "cog_competence",
        "cog_confidence",
        "cog_clarity",
        "cog_ram_load",
        "cog_autonomy",
        "cog_temperance",
        "cog_craving",
        "cog_anxiety",
        "cog_rumination",
        "cog_validation_hunger",
        "cog_stress_source",
        "cog_social_battery",
        "cog_hunger",
        "cog_libido",
    ],
    "habits_entropy": [
        "h_clean_diet",
        "h_nutrition_goal",
        "h_water_goal",
        "h_creatine",
        "h_sunlight_am",
        "h_clean_qg",
        "h_spiritual_anchor",
        "h_wind_down",
        "bh_cheap_dopamine",
        "bh_shiny_object",
        "bh_temperance_breach",
    ],
    "semantic_logs": [
        "ctx_bio_log",
        "ctx_exec_log",
        "ctx_poly_log",
        "ctx_psy_log",
    ],
}

# ---------------------------------------------------------------------------
# 4. FRONTEIRA DOS 3 GRUPOS (KERNEL v5.1.5 — ZERO CHUTE POR OMISSÃO)
# ---------------------------------------------------------------------------
# Grupo 1: Sensores automáticos e determinísticos
AUTO_SENSOR_FIELDS: List[str] = [
    "env_weather",
    "env_temp_min",
    "env_temp_max",
    "env_humidity_avg",
    "env_pressure_delta",
    "env_aqi_pollen",
    "env_daylight_h",
    "bio_sleep_hours",
    "poly_domains",
    "poly_modalities",
    "poly_mode",
    "poly_depth",
    "poly_cross_pollination",
    "poly_hyperfocus_pull",
    "poly_shadow_friction",
    "ctx_entities",
    "ctx_bio_log",
    "ctx_exec_log",
    "ctx_poly_log",
    "ctx_psy_log",
]

# Grupo 2: Inferíveis estritamente a partir de relato fático circunstancial
NARRATIVE_INFERABLE_FIELDS: List[str] = [
    "env_work_alone",
    "env_social_exposure",
    "exec_work_mode",
    "exec_focus_areas",
    "exec_shipped",
    "exec_batching_kept",
    "exec_external_friction",
    "exec_procrastination",
]

# Grupo 3: Variáveis internas e subjetivas — TERMINANTEMENTE PROIBIDO CHUTAR OU SILENCIAR
STRICT_HUMAN_FIELDS: List[str] = [
    "bio_bed_time",
    "bio_wake_time",
    "bio_sleep_quality",
    "bio_sleep_inertia",
    "bio_sleep_interruptions",
    "bio_crash_time",
    "bio_last_meal_time",
    "bio_weight",
    "bio_training_type",
    "bio_training_load",
    "bio_skin_barrier",
    "bio_gut_state",
    "bio_discomfort",
    "bio_symptoms",
    "bio_caffeine_doses",
    "bio_late_caffeine",
    "bio_alcohol",
    "bio_meds_taken",
    "exec_deep_work_h",
    "exec_screen_time_h",
    "exec_cognitive_load",
    "exec_flow_state",
    "exec_fragmentation",
    "exec_leverage",
    "cog_day_rating",
    "cog_mood",
    "cog_energy",
    "cog_drive",
    "cog_drive_source",
    "cog_competence",
    "cog_confidence",
    "cog_clarity",
    "cog_ram_load",
    "cog_autonomy",
    "cog_temperance",
    "cog_craving",
    "cog_anxiety",
    "cog_rumination",
    "cog_validation_hunger",
    "cog_stress_source",
    "cog_social_battery",
    "cog_hunger",
    "cog_libido",
    "h_clean_diet",
    "h_nutrition_goal",
    "h_water_goal",
    "h_creatine",
    "h_sunlight_am",
    "h_clean_qg",
    "h_spiritual_anchor",
    "h_wind_down",
    "bh_cheap_dopamine",
    "bh_shiny_object",
    "bh_temperance_breach",
]


def get_daily_path(dt: datetime | None = None) -> Path:
    """Retorna o caminho físico canônico da Daily Note para a data fornecida (ou hoje)."""
    target = dt or datetime.now()
    year_str = target.strftime("%Y")
    month_folder = MONTH_NAMES_EN[target.month]
    iso_year, iso_week, _ = target.isocalendar()
    sprint_folder = f"Sprint-{iso_week:02d}"
    filename = f"{target.strftime('%d-%m-%Y')}.md"
    return CENTRAL_DIR / "Personal" / "Journal" / year_str / month_folder / sprint_folder / filename


def get_season_south(dt: datetime | None = None) -> str:
    """Calcula a estação climática no Hemisfério Sul para a data fornecida."""
    target = dt or datetime.now()
    m, d = target.month, target.day
    if (m == 12 and d >= 21) or m in (1, 2) or (m == 3 and d < 20):
        return "summer"
    if (m == 3 and d >= 20) or m in (4, 5) or (m == 6 and d < 21):
        return "autumn"
    if (m == 6 and d >= 21) or m in (7, 8) or (m == 9 and d < 22):
        return "winter"
    return "spring"
