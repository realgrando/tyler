---
month: <% tp.date.now("MM") %>
year: <% tp.date.now("YYYY") %>
collection: week
Created: 
Updated: 
Aliases: 
Tags: 
Area: Journal
node_size: 15
---

**What's the Week's Focus?**
**The Week:**

---

```dataviewjs
// ⚙️ CONFIGURAÇÃO
const goalsFolder = "Central/Pessoal/Targets Base/Goals";

// --- 1. CALCULAR O INTERVALO (LÓGICA BLINDADA MENSAL) ---
const path = dv.current().file.path;
const name = dv.current().file.name;

const yearMatch = path.match(/\/(\d{4})\//);
// Tenta achar o mês na pasta (ex: Janeiro-01)
const monthMatch = path.match(/\/([a-zA-Zç]+)-(\d{2})\//);
const weekMatch = name.match(/week-(\d+)/i);

let startOfWeek, endOfWeek;

// Se achou Ano + Mês + Semana (Estrutura: 2026/Janeiro-01/Week-02)
if (yearMatch && monthMatch && weekMatch) {
    const year = parseInt(yearMatch[1]);
    const month = parseInt(monthMatch[2]) - 1; // JS usa 0-11
    const weekNum = parseInt(weekMatch[1]);

    // Pega o dia 1º do Mês
    const firstDayOfMonth = moment({ year: year, month: month, day: 1 });
    // Descobre onde começa a semana desse dia 1º (mesmo que seja no mês anterior)
    const anchorStart = firstDayOfMonth.clone().startOf('isoWeek');

    // Soma o número de semanas para chegar na semana certa do mês
    startOfWeek = anchorStart.clone().add(weekNum - 1, 'weeks');
    endOfWeek = startOfWeek.clone().endOf('isoWeek');

} else if (yearMatch && weekMatch) {
    // Fallback: Se não achar a pasta do mês, usa o ISO padrão (funciona se for Week 01-52 direto)
    const year = yearMatch[1];
    const week = weekMatch[1].padStart(2, '0');
    const weekObj = moment(`${year}-W${week}`, "GGGG-Www");
    startOfWeek = weekObj.clone().startOf('isoWeek');
    endOfWeek = weekObj.clone().endOf('isoWeek');
} else {
    // Fallback final: Hoje
    startOfWeek = moment().startOf('isoWeek');
    endOfWeek = moment().endOf('isoWeek');
}

// --- 2. ESTILO ---
const noWrap = (text, align = "center") => 
    `<div style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-align: ${align}; width: 100%; min-width: 80px;">${text || "-"}</div>`;

// --- 3. BUSCAR E FILTRAR (Sua Lógica Perfeita Mantida) ---
const pages = dv.pages(`"${goalsFolder}"`)
    .where(p => ["weekly", "week"].includes((p.Type || "").toString().toLowerCase()))
    .where(p => {
        if (!p.Deadline) return false;

        let goalMoment;
        if (typeof p.Deadline === 'string') {
             goalMoment = moment(p.Deadline, ["DD-MM-YYYY", "YYYY-MM-DD"]);
        } else if (p.Deadline.ts) {
             goalMoment = moment(p.Deadline.ts);
        } else { return false; }

        if (!goalMoment.isValid()) return false;

        // --- REGRAS DE STATUS ---
        const status = (p.Status || "").toString().toLowerCase();
        
        // Definição de "Finalizado / Inativo" (Esconde do passado e da execução ativa)
        const isFinished = status.includes("done") || 
                           status.includes("completed") || 
                           status.includes("cancel") || 
                           status.includes("archive") ||
                           status.includes("paused");

        // --- REGRAS DE TEMPO ---
        
        // 1. É desta semana? (Calculada pelo mês correto)
        const isThisWeek = goalMoment.isBetween(startOfWeek, endOfWeek, 'day', '[]'); 
        
        // 2. É Rollover? (Passado Pendente)
        const isPastPending = (goalMoment.isBefore(startOfWeek, 'day') && !isFinished);

        return isThisWeek || isPastPending;
    })
    .sort(p => moment(p.Deadline, ["DD-MM-YYYY", "YYYY-MM-DD"]), 'asc')
    .sort(p => p.difficulty, 'desc');

// --- 4. RENDERIZAR ---
if (pages.length === 0) {
    dv.paragraph(`_Nenhuma meta para ${startOfWeek.format("DD/MM")} a ${endOfWeek.format("DD/MM")}._`);
} else {
    dv.table(
        ["Meta Semanal", "Status", "Deadline", "Diff"],
        pages.map(p => {
             let displayDate = "-";
             if (typeof p.Deadline === 'string') displayDate = p.Deadline;
             else if (p.Deadline && p.Deadline.ts) displayDate = dv.date(p.Deadline).toFormat("dd-MM-yyyy");

             return [
                p.file.link,
                noWrap(p.Status),
                noWrap(displayDate, "center"),
                noWrap(p.difficulty, "center")
            ]
        })
    );
}
```


```dataviewjs
// ⚙️ CONFIGURAÇÃO
const goalsFolder = "Central/Pessoal/Targets Base/Goals";

// --- 1. DESCOBRIR O MÊS DA NOTA (PELA PASTA) ---
const path = dv.current().file.path;

// Procura por "2026" e "Janeiro-01" no caminho do arquivo
const yearMatch = path.match(/\/(\d{4})\//);
const monthMatch = path.match(/\/([a-zA-Zç]+)-(\d{2})\//);

let targetMonthStart;

if (yearMatch && monthMatch) {
    const year = parseInt(yearMatch[1]);
    const month = parseInt(monthMatch[2]) - 1; // JS usa 0-11
    // Define o mês exato baseado na pasta
    targetMonthStart = moment({ year: year, month: month, day: 1 });
} else {
    // Fallback: Se não achar a pasta (ex: arquivo solto), usa o mês atual
    targetMonthStart = moment().startOf('month');
}

// --- 2. ESTILO (Mesmo da Weekly para consistência) ---
const noWrap = (text, align = "center") => 
    `<div style="white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-align: ${align}; width: 100%; min-width: 80px;">${text || "-"}</div>`;

// --- 3. BUSCAR E FILTRAR ---
const pages = dv.pages(`"${goalsFolder}"`)
    .where(p => ["monthly", "month"].includes((p.Type || "").toString().toLowerCase())) // Filtra só as Mensais
    .where(p => {
        if (!p.Deadline) return false;

        // Leitura segura da data
        let goalMoment;
        if (typeof p.Deadline === 'string') {
             goalMoment = moment(p.Deadline, ["DD-MM-YYYY", "YYYY-MM-DD"]);
        } else if (p.Deadline.ts) {
             goalMoment = moment(p.Deadline.ts);
        } else { return false; }

        if (!goalMoment.isValid()) return false;

        // REGRA ÚNICA: O Mês e o Ano da meta batem com o Mês e Ano da pasta?
        // Mostra todos os status (Done, Active, Cancel), contanto que seja deste mês.
        const isSameMonth = (goalMoment.month() === targetMonthStart.month()) && 
                            (goalMoment.year() === targetMonthStart.year());

        return isSameMonth;
    })
    .sort(p => p.difficulty, 'desc'); // Ordena por dificuldade (ou mude para Deadline)

// --- 4. RENDERIZAR ---
if (pages.length === 0) {
    dv.paragraph(`_Nenhuma meta mensal definida para ${targetMonthStart.format("MMMM/YYYY")}._`);
} else {
    dv.table(
        ["Meta Mensal", "Status", "Deadline", "Diff"],
        pages.map(p => {
             let displayDate = "-";
             if (typeof p.Deadline === 'string') displayDate = p.Deadline;
             else if (p.Deadline && p.Deadline.ts) displayDate = dv.date(p.Deadline).toFormat("dd-MM-yyyy");

             return [
                p.file.link,
                noWrap(p.Status),
                noWrap(displayDate, "center"),
                noWrap(p.difficulty, "center")
            ]
        })
    );
}
```

---

**Notas Criadas Nesta Semana**
```dataviewjs
const lux = dv.luxon;

// 1. Tenta pegar a data escrita no YAML (propriedade 'created')
// Se seu YAML for "DD-MM-YYYY", precisamos converter o texto para data
let base = dv.current().created;
let dateObj;

if (base) {
    // Verifica se é texto (DD-MM-YYYY) e converte
    if (typeof base === 'string') {
        dateObj = lux.DateTime.fromFormat(base, "dd-MM-yyyy");
        if (!dateObj.isValid) dateObj = lux.DateTime.fromFormat(base, "yyyy-MM-dd"); // tenta ISO
    } else {
        // Se o Dataview já reconheceu como data
        dateObj = base; 
    }
} else {
    // Fallback: Se não tiver YAML, usa a data do arquivo
    dateObj = dv.current().file.ctime;
}

// Garante que temos um objeto Luxon válido
if (!dateObj || !dateObj.isValid) dateObj = dv.luxon.DateTime.now();

// Define o intervalo da semana baseada nessa data
const start = dateObj.startOf("week");
const end   = dateObj.endOf("week");

// Query
const created = dv.pages()
  .where(p => {
    const c = p.file.ctime;
    return c >= start && c <= end && p.file.path !== dv.current().file.path;
  })
  .sort(p => p.file.ctime, 'desc');

if (created.length > 0) {
    dv.list(created.map(p => `${p.file.link} <span style='opacity:0.6; font-size:0.8em'>(${p.file.ctime.toFormat("dd/MM HH:mm")})</span>`));
} else {
    dv.paragraph("_Nenhuma nota criada nesta semana exata._");
}
```

---
🔗 Aliases:
📁 Year: [[<% tp.date.now("YYYY") %>-Y]]
🏷️ Tags: #journal 

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`