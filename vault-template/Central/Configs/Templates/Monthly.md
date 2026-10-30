---
month: <% tp.date.now("MM-YYYY") %>
year: <% tp.date.now("YYYY") %>
collection: month
Created: 
Updated: 
Area: Journal
node_size: 30
---
📁 Year: [[<% tp.date.now("YYYY") %>-Y|<% tp.date.now("YYYY") %>]]
**What I Expect This Month?**
**The Month:**

---

```dataviewjs
// ============================================================
// 🎯 MONTHLY GOALS TRACKER (FORMAT FIX)
// ============================================================

const currentNote = dv.current();

// 1. VALIDAÇÃO DO MÊS ATUAL (DA NOTA)
if (!currentNote.month) {
    dv.paragraph("⚠️ **Erro:** O campo `month` (ex: 01-2026) está vazio nesta nota.");
} else {
    // Força leitura MM-YYYY (ex: 01-2026)
    const currentMonth = moment(currentNote.month.toString(), "MM-YYYY");
    
    // 2. BUSCA E FILTRAGEM
    const goals = dv.pages('"Central/Pessoal/Targets Base/Goals"')
        .where(p => ["monthly", "month"].includes((p.Type || "").toString().toLowerCase()) && p.Deadline);

    const filteredGoals = goals.where(p => {
        // Tenta ler o Deadline como BR (DD-MM-YYYY) ou ISO
        // O toString() garante que não quebre se for número
        const dStr = p.Deadline.toString(); 
        const goalDate = moment(dStr, ["DD-MM-YYYY", "YYYY-MM-DD"]);
        
        if (!goalDate.isValid()) return false; // Pula datas quebradas

        // Lógica de Arrasto
        const isThisMonth = goalDate.isSame(currentMonth, 'month');
        const isOldAndActive = goalDate.isBefore(currentMonth, 'month') && ["active", "in_progress"].includes((p.Status || "").toString().toLowerCase());

        return isThisMonth || isOldAndActive;
    });

    // 3. RENDERIZAÇÃO
    if (filteredGoals.length === 0) {
        dv.paragraph("_Nenhuma meta encontrada para este período._");
    } else {
        dv.table(
            ["Meta Mensal", "Status", "Deadline", "Difficulty"],
            filteredGoals
            .sort(p => ["active", "in_progress"].includes((p.Status || "").toString().toLowerCase()) ? 0 : 1) // Ativos no topo
            .map(p => [
                p.file.link,
                p.Status,
                p.Deadline, 
                p.Difficulty
            ])
        );
    }
}
```

> [!example] Anual Goals:
> ```dataview
> TABLE WITHOUT ID file.link AS "Meta", status AS "Status", deadline AS "Deadline", difficulty AS "Difficulty"
> FROM "Central/Pessoal/Targets Base/Goals"
> WHERE lower(string(Type)) = "annual" OR Type = "Anual"
> ```

>[!quote] Weeks from this month:
>```dataviewjs
>const monthFolder = dv.current().file.folder;
>// ex.: "Central/Pessoal/Targets/Goals/2025/November-11"
>
>const weeks = dv.pages()
> .where(p =>
>    // está dentro do mês
>   p.file.folder.startsWith(monthFolder + "/Week-") &&
>    // e é o arquivo principal da semana (não um dia)
>    p.file.name.toLowerCase().startsWith("week-")
>  )
>  .sort(p => p.file.name);
>
>dv.list(weeks.map(w => w.file.link));

---
##### Books From This Month


##### Created This Month
```dataviewjs
// pega mês/ano do frontmatter
const fmMonth = dv.current().month;        // ex: "11-2025"
const fmYear  = dv.current().year;         // ex: 2025

 // normaliza
 const [mmStr, yyyyStr] = typeof fmMonth === "string"
   ? fmMonth.replace("/", "-").split("-")
   : [String(dv.current().file.ctime.month), String(dv.current().file.ctime.year)];
 const month = Number(mmStr);
 const year  = Number(fmYear ?? yyyyStr);

 const created = dv.pages()
   .where(p => p.file.ctime.year === year && p.file.ctime.month === month)
   .sort(p => p.file.ctime, 'desc');

 dv.list(created.map(p => `${p.file.link} — ${p.file.ctime.toFormat("dd/LL HH:mm")}`));
```

---
🔗 Aliases:
🏷️ Tags: #journal 

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`