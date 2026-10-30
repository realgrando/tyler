---
Class: classHub
Type: VentureHub
Venture: 
Priority: High
Created: <% tp.date.now("DD-MM-YYYY HH:mm") %>
Updated: <% tp.date.now("DD-MM-YYYY HH:mm") %>
Area: Profissional
tags:
  - profissional
  - hub
Aliases: []
---
📁 [[Profissional]] | **Venture:** `=this.Venture` | **Priority:** `=this.Priority`

> [!quote] **Description:**
> Escreva aqui a visão geral deste pilar ou projeto.

---

```dataviewjs
const current = dv.current();
const vName = current.file.name;
const checkLink = (prop) => prop && String(prop).includes(vName);
const matchesVenture = (p) => checkLink(p.Venture) || checkLink(p.Project);
const isGoalActive = (p) => String(p.Status || "").toLowerCase() === "in_progress";

const goals = dv.pages('"Central/Pessoal/Targets Base/Goals"')
  .where(p => {
    if (!isGoalActive(p)) return false;
    if (matchesVenture(p)) return true;
    if (p["Linked Goal"]) {
      const mPage = dv.page(p["Linked Goal"].path || String(p["Linked Goal"]).replace(/[\[\]]/g, ""));
      if (mPage && matchesVenture(mPage)) return true;
    }
    return false;
  })
  .sort(p => p.Type, "desc");

if (goals.length > 0) {
  dv.table(
    ["Active Goal", "Scope", "Deadline", "Difficulty"],
    goals.map(g => [g.file.link, g.Type ?? "—", g.Deadline ?? "—", g.Difficulty ?? "—"])
  );
}

const proDocs = dv.pages('"Central/Profissional"')
  .where(p => p.file.name !== vName && matchesVenture(p))
  .sort(p => p.Type, "asc");

if (proDocs.length > 0) {
  dv.table(
    ["Artifact / Project", "Type", "Status", "Updated"],
    proDocs.map(p => [
      p.file.link,
      p.Type ?? "Document",
      p.Status ?? "—",
      p.file.mtime ? p.file.mtime.toFormat("dd/MM/yy") : "—"
    ])
  );
}
```
