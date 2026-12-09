---
Class: classDaily
Link: "[[<% tp.date.now("YYYY") %>-Y]]"
tags:
  - daily
date: <% tp.date.now("YYYY-MM-DD") %>
day_of_week: <% tp.date.now("E") %>
season: spring
day_type: normal

# 1. AMBIENTE & EXÓGENO (env_)
env_weather:
env_temp_min:
env_temp_max:
env_humidity_avg:
env_pressure_delta:
env_aqi_pollen:
env_daylight_h:
env_work_alone:
env_social_exposure:

# 2. BIOLOGIA, FISIOLOGIA & SONO (bio_)
bio_bed_time:
bio_wake_time:
bio_sleep_hours:
bio_sleep_quality:
bio_sleep_inertia:
bio_sleep_interruptions:
bio_crash_time: null
bio_last_meal_time:
bio_weight:
bio_training_type:
bio_training_load:
bio_skin_barrier:
bio_gut_state:
bio_discomfort:
bio_symptoms: []
bio_caffeine_doses:
bio_late_caffeine:
bio_alcohol:
bio_meds_taken: []

# 3. EXECUÇÃO, ENGENHARIA & TRABALHO (exec_)
exec_deep_work_h:
exec_screen_time_h:
exec_work_mode:
exec_focus_areas: []
exec_cognitive_load:
exec_flow_state:
exec_fragmentation:
exec_external_friction:
exec_procrastination:
exec_batching_kept:
exec_shipped:

# 4. SÍNTESE POLÍMATA & REPERTÓRIO (poly_)
poly_domains: []
poly_modalities: []
poly_mode:
poly_depth:
poly_cross_pollination:
poly_hyperfocus_pull:
poly_shadow_friction: []

# 5. PSICOLOGIA, TEMPERANÇA & AFETO (cog_)
cog_day_rating:
cog_mood:
cog_energy:
cog_drive:
cog_drive_source:
cog_competence:
cog_confidence:
cog_clarity:
cog_ram_load:
cog_autonomy:
cog_temperance:
cog_anxiety:
cog_rumination:
cog_validation_hunger:
cog_stress_source: []
cog_social_battery:
cog_hunger:
cog_libido:

# 6. HÁBITOS & ENTROPIA COMPORTAMENTAL (h_ / bh_)
h_clean_diet:
h_nutrition_goal:
h_water_goal:
h_creatine:
h_sunlight_am:
h_clean_qg:
h_spiritual_anchor:
h_wind_down:
bh_cheap_dopamine:
bh_shiny_object:
bh_temperance_breach: []

# 7. CAMADA SEMÂNTICA & GRAFO (ctx_)
ctx_entities: []
ctx_bio_log: ""
ctx_exec_log: ""
ctx_poly_log: ""
ctx_psy_log: ""

# METADADOS DE CONTROLE
Created: <% tp.date.now("DD-MM-YYYY HH:mm") %>
Updated: <% tp.date.now("DD-MM-YYYY HH:mm") %>
Area: Journal
Aliases:
---
```dataviewjs
// ============================================================
// ⚙️ CONFIGURAÇÕES GERAIS
// ============================================================
const charLimit = 12;        
const cycleFolder = "Central/Pessoal/Cycles"; 
const goalsFolder = "Central/Pessoal/Targets Base/Goals"; 
const libPath = "Central/Study/Literature/Subjects/Library";
const studyPath = "Central/Study"; 

// ============================================================
// 🛠️ FUNÇÕES & UTILITÁRIOS
// ============================================================
const trunc = (s, n) => (s && s.length > n) ? s.substr(0, n).trim() + '..' : s;
const norm = (s) => (s ?? "").toString().toLowerCase().trim();
const getSt = (p) => norm(p.Status || p.status);

// 🔥 NOVA FUNÇÃO: Cria links HTML nativos do Obsidian para funcionar dentro da tabela
const htmlLink = (path, text) => `<a class="internal-link" data-href="${path}" href="${path}">${text}</a>`;

// ============================================================
// 1. LEITURA & ESTUDOS
// ============================================================
const books = dv.pages(`"${libPath}"`)
    .where(p => p.Class === "classBook" && p.Class !== "classHub" && getSt(p) === "in_progress")
    .sort(p => p.file.mtime, "desc");
const readingList = books.length > 0
    ? books.map(b => dv.fileLink(b.file.path, false, trunc(b.file.name, charLimit))).join(" - ") : null;

const studies = dv.pages(`"${studyPath}"`)
    .where(p => p.Class !== "classHub" && getSt(p) === "in_progress")
    .where(p => p.Class === "classSubject" || p.file.name === "Driver") 
    .sort(p => p.file.mtime, "desc");

const studyList = studies.length > 0
    ? studies.map(s => dv.fileLink(s.file.path, false, trunc(s.file.name, charLimit))).join(" - ") : null;

// ============================================================
// 1.5 PROJETOS ATIVOS (PROFISSIONAL)
// ============================================================
const pro = dv.pages('"Central/Profissional"')
    .where(p => p.Class === "classPro" && (p.Type === "Venture" || p.Type === "Project") && getSt(p) === "in_progress")
    .sort(p => p.Type, "desc");

const proList = pro.length > 0
    ? pro.map(p => dv.fileLink(p.file.path, false, trunc(p.file.name, charLimit))).join(" | ") : null;

// ============================================================
// 2. CICLO (TREINO & DIETA)
// ============================================================
let fileMoment = moment(dv.current().file.name, "DD-MM-YYYY");
if (!fileMoment.isValid()) fileMoment = moment();
const todayName = fileMoment.locale('en').format('dddd');
const cycle = dv.pages(`"${cycleFolder}"`)
    .where(p => p.Class === "classCycles" && p.Current === true).first();

let cycleLink = "[[Cycles]]";
let trainTxt = "Rest";
let nextTrainTxt = "Rest";
let dietTxt = "-";

if (cycle) {
    cycleLink = cycle.file.link;
    trainTxt = cycle[todayName] ? cycle[todayName].toString() : "Rest";
    
    const daysWeek = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    const todayIdx = daysWeek.indexOf(todayName);
    for (let i = 1; i <= 7; i++) {
        let nextDay = daysWeek[(todayIdx + i) % 7];
        let val = (cycle[nextDay] ?? "").toString();
        if (val && val.toLowerCase() !== "rest" && val.trim() !== "") {
            nextTrainTxt = val;
            break;
        }
    }
    dietTxt = `${cycle.Calories ? '🔥'+cycle.Calories : ''} | ${cycle.Macros||''} - ${cycle.Water ? '💧'+cycle.Water : ''}`; 
}

// ============================================================
// 3. SOURCE & NAVEGAÇÃO
// ============================================================
const currentFolder = dv.current().file.folder; 
const parts = currentFolder.split("/");
const depth = parts.length;

const wName = parts[depth - 1]; 
const mName = parts[depth - 2];
const yName = parts[depth - 3];

const wPath = `${currentFolder}/${wName.toLowerCase()}`;
const mPath = `${parts.slice(0, -1).join("/")}/${mName.toLowerCase()}`;
const yPath = `${parts.slice(0, -2).join("/")}/${yName}-Y`;

const wLink = dv.page(wPath) ? dv.fileLink(wPath, false, wName) : wName;
const mLink = dv.page(mPath) ? dv.fileLink(mPath, false, mName) : mName;
const yLink = dv.page(yPath) ? dv.fileLink(yPath, false, yName) : yName;

// ============================================================
// 4. METAS (TARGETS)
// ============================================================
const isGoalActive = (p) => getSt(p) === "in_progress";

// 🔥 AJUSTE: Agora mapeamos para HTML Link direto, não Dataview Link
const wGoals = dv.pages(`"${goalsFolder}"`)
    .where(p => ["weekly", "week"].includes(norm(p.Type)) && isGoalActive(p))
    .sort(p => p.difficulty, "desc")
    .map(p => `▪ ${htmlLink(p.file.path, p.file.name)}`); // Cria item da lista com link

const mGoals = dv.pages(`"${goalsFolder}"`)
    .where(p => ["monthly", "month"].includes(norm(p.Type)) && isGoalActive(p))
    .map(p => `▪ ${htmlLink(p.file.path, p.file.name)}`);

// Fallback Links (HTML)
const wFallback = dv.page(wPath) ? htmlLink(wPath, "📝 Definir Foco Semanal") : "Definir Foco";
const mFallback = dv.page(mPath) ? htmlLink(mPath, "🎯 Definir Foco Mensal") : "Definir Foco";

// Formatação Vertical
const wGoalsHtml = wGoals.length > 0 ? wGoals.join("<br>") : `<em>${wFallback}</em>`;
const mGoalsHtml = mGoals.length > 0 ? mGoals.join("<br>") : `<em>${mFallback}</em>`;

// ============================================================
// 🖥️ RENDERIZAÇÃO FINAL
// ============================================================

// Linha 1: Navegação
dv.span(`📁 [[Library]] | [[Cinema]] | [[Academy]] | [[Profissional]] | [[Central/Pessoal/Studio/Studio|Studio]] | [[Visionboard]] | ${cycleLink}<br>`);
dv.span(`**Source:** ${wLink} - ${mLink} - ${yLink}<br>`);

// Linha 2: Leitura
if (readingList) dv.span(`**Reading:** ${readingList}<br>`);
if (studyList) dv.span(`**Studying:** ${studyList}<br>`);
if (proList) dv.span(`**Projects:** ${proList}<br>`);

// Linha 3: Bio
dv.span(`**Workout:** ${trunc(trainTxt, 25)} > **Next:** ${trunc(nextTrainTxt, 25)}<br>`);
dv.span(`**Diet:** ${dietTxt}`);
dv.span("<br><br>");
// ============================================================
// 4. METAS (TARGETS)
// ============================================================
const metricsFolder = "Central/Pessoal/Targets Base/Metrics";
const metrics = dv.pages(`"${metricsFolder}"`)
    .where(p => {
        const status = (p.Status || "").toString().toLowerCase();
        return p.Class === "classMetric" && !["done", "completed", "archived", "cancel", "canceled"].includes(status);
    })
    .sort(p => p.Deadline, "asc");

let metricsContent = "";
if (metrics.length === 0) {
    metricsContent = "<em>Nenhuma métrica ativa.</em>";
} else {
    metricsContent = metrics.map(p => {
        const prog = p.Progress || "0%";
        const dead = p.Deadline || "-";
        return `📉 ${htmlLink(p.file.path, p.file.name)} <span style="opacity: 0.4;">|</span> <b>${prog}</b> <span style="opacity: 0.4;">|</span> 📅 ${dead}`;
    }).join("<br>");
}


// ============================================================
// 5. RECENTES (ABERTAS, CRIADAS E ATUALIZADAS)
// ============================================================
let recentPaths = [];
try {
    recentPaths = app.workspace.getLastOpenFiles();
} catch(e) {}

let recentsHtml = "<span style='font-size: 0.9em;'><b>👀 Abertas Recentemente:</b></span><br>";
let validOpenedCount = 0;
if (recentPaths && recentPaths.length > 0) {
    let validOpened = [];
    for(let path of recentPaths) {
        if(path !== dv.current().file.path && path.endsWith('.md')) {
            let file = app.metadataCache.getFirstLinkpathDest(path, "");
            if(file) {
                validOpened.push(`<span style='font-size: 0.9em;'>▪ ${htmlLink(file.path, file.name.replace(".md", ""))}</span>`);
                if(validOpened.length >= 5) break;
            }
        }
    }
    if(validOpened.length > 0) {
        recentsHtml += validOpened.join("<br>") + "<br>";
        validOpenedCount = validOpened.length;
    }
}
if(validOpenedCount === 0) {
    recentsHtml += "<span style='font-size: 0.9em;'><em>Nenhuma.</em></span><br>";
}

// ---------------- Criadas Hoje ----------------
const createdToday = dv.pages().where(p => moment(p.file.ctime.ts).isSame(fileMoment, 'day') && p.file.path !== dv.current().file.path).sort(p => p.file.ctime, 'desc').limit(5);

recentsHtml += "<br><span style='font-size: 0.9em;'><b>🌟 Criadas Hoje:</b></span><br>";
if (createdToday.length === 0) {
    recentsHtml += "<span style='font-size: 0.9em;'><em>Nenhuma.</em></span><br>";
} else {
    recentsHtml += createdToday.map(p => `<span style='font-size: 0.9em;'>▪ ${htmlLink(p.file.path, p.file.name)}</span>`).join("<br>") + "<br>";
}

// ---------------- Atualizadas Recentemente ----------------
const updatedRecently = dv.pages().where(p => p.file.path !== dv.current().file.path && !moment(p.file.ctime.ts).isSame(fileMoment, 'day')).sort(p => p.file.mtime, 'desc').limit(5);

recentsHtml += "<br><span style='font-size: 0.9em;'><b>🔄 Atualizadas:</b></span><br>";
if (updatedRecently.length === 0) {
    recentsHtml += "<span style='font-size: 0.9em;'><em>Nenhuma.</em></span>";
} else {
    recentsHtml += updatedRecently.map(p => `<span style='font-size: 0.9em;'>▪ ${htmlLink(p.file.path, p.file.name)}</span>`).join("<br>");
}

const recentsDetails = `<details style="cursor: pointer; margin: 0 !important; border: none !important; outline: none !important;"><summary style="padding: 6px 12px; margin: 0 !important; border-top: 1px solid var(--background-modifier-border) !important; border-bottom: none !important; background-color: rgba(128, 128, 128, 0.08); font-weight: 500; font-size: 0.95em; outline: none; list-style-position: inside; opacity: 0.9;">⚡ Notas Recentes</summary><div style="padding: 10px 12px; line-height: 1.4em; border-bottom: none !important;">${recentsHtml}</div></details>`;

// ============================================================
// 6. NOTAS FIXADAS (Personalize com as notas que você mais acessa)
// ============================================================
const pinnedConfigs = [
    { name: "Visionboard", target: "Visionboard", fallback: "Central/Pessoal/Visionboard.md" },
    { name: "Coisas a Ajustar", target: "Things to adjust", fallback: "Central/Pessoal/1. Inbox/Things to adjust.md" },
    { name: "Ciclo Ativo", target: "Cycle 1", fallback: "Central/Pessoal/Cycles/Cycle 1.md" }
];

let pinnedHtml = pinnedConfigs.map(item => {
    let file = app.metadataCache.getFirstLinkpathDest(item.target, "") || 
               app.metadataCache.getFirstLinkpathDest(item.name, "");
    let path = file ? file.path : item.fallback;
    return `▪ ${htmlLink(path, item.name)}`;
}).join("<br>");

const pinnedDetails = `<details style="cursor: pointer; margin: 0 !important; border: none !important; outline: none !important;"><summary style="padding: 6px 12px; margin: 0 !important; border-top: 1px solid var(--background-modifier-border) !important; border-bottom: none !important; background-color: rgba(128, 128, 128, 0.08); font-weight: 500; font-size: 0.95em; outline: none; list-style-position: inside; opacity: 0.9;">📌 Notas Fixadas</summary><div style="padding: 10px 12px; line-height: 1.5em; font-size: 0.95em; border-bottom: none !important;">${pinnedHtml}</div></details>`;

const tableContent = `<div style="border: 1px solid var(--background-modifier-border); border-radius: 6px; overflow: hidden;"><table style="width:100%; border-collapse: collapse; border: none !important; margin: 0 !important;"><tr style="background-color: var(--background-secondary);"><th style="text-align:left; width:50%; padding: 8px; border-bottom: 1px solid var(--background-modifier-border) !important;">Weekly Focus</th><th style="text-align:left; width:50%; padding: 8px; border-bottom: 1px solid var(--background-modifier-border) !important;">Monthly Focus</th></tr><tr><td style="vertical-align:top; padding: 8px 8px 6px 8px; border-right: 1px solid var(--background-modifier-border) !important; border-bottom: none !important;">${wGoalsHtml}</td><td style="vertical-align:top; padding: 8px 8px 6px 8px; border-bottom: none !important;">${mGoalsHtml}</td></tr></table><details style="cursor: pointer; margin: 0 !important; border: none !important; outline: none !important;"><summary style="padding: 6px 12px; margin: 0 !important; border-top: 1px solid var(--background-modifier-border) !important; border-bottom: none !important; background-color: rgba(128, 128, 128, 0.08); font-weight: 500; font-size: 0.95em; outline: none; list-style-position: inside; opacity: 0.9;">📊 Métricas</summary><div style="padding: 10px 12px; line-height: 1.5em; font-size: 0.95em; border-bottom: none !important;">${metricsContent}</div></details>${recentsDetails}${pinnedDetails}</div>`;

dv.el("div", tableContent);

// ============================================================
// 🔗 ABERTURA DE LINKS EM NOVA ABA (PRESERVA A DAILY)
// ============================================================
const currentDailyPath = dv.current().file.path;
const setupLinkHandler = (el) => {
    if (!el) return;
    if (el._dailyTabLinkHandler) {
        el.removeEventListener("click", el._dailyTabLinkHandler, true);
    }
    el._dailyTabLinkHandler = (evt) => {
        const link = evt.target.closest("a.internal-link");
        if (link) {
            const href = link.getAttribute("data-href") || link.getAttribute("href");
            if (href) {
                evt.preventDefault();
                evt.stopImmediatePropagation();
                app.workspace.openLinkText(href, currentDailyPath, "tab");
            }
        }
    };
    el.addEventListener("click", el._dailyTabLinkHandler, true);
};

setupLinkHandler(dv.container);
const leafEl = dv.container.closest(".workspace-leaf");
if (leafEl) {
    setupLinkHandler(leafEl);
} else {
    setTimeout(() => {
        const delayedLeaf = dv.container?.closest(".workspace-leaf");
        if (delayedLeaf) setupLinkHandler(delayedLeaf);
    }, 100);
}
``` 

---

**Day plan**

**What I want feel and do today:** 

**The Day:** 

**Grate:** 

**Resumo cronologico do dia (AI):**

---
🔗 Aliases:
📁 Year: [[<% tp.date.now("YYYY") %>-Y]]
🏷️ Tags: #journal

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`
