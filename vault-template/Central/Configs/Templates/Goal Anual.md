---
Class: classGoal
Type: annual
Status: in_progress
Subject: 
Venture: 
Linked Goal: 
Deadline:
Difficulty:
Year: <% tp.date.now("YYYY") %>
Creation: <% tp.date.now("DD-MM-YYYY") %>
Pillar:
DoneAt: Not Done
Created: 
Updated: 
Area: Goals
---

<%*
const targetFolder = "Central/Pessoal/Targets Base/Goals/Annual";
const newPath = `${targetFolder}/${tp.file.title}`;

if (tp.file.path !== newPath) {
  await tp.file.move(newPath);
}
%>

> **Type:** `=this.Type` | **Status:** *`=this.Status`* | **Subject:** `=this.Subject` | **Venture:** `=this.Venture`
> **Creation:** *`=this.Creation`* | **Deadline:** *`=this.Deadline`* | **Pilar:** `=this.Pillar` | **Difficulty:** `=this.Difficulty`

---

⚡**Description:**

**why is important?**
**how know finish?**

---

📏 **Métricas desta meta**
```dataview
TABLE WITHOUT ID file.link AS "Métrica", Current AS "Atual", Target AS "Alvo", Progress AS "%"
FROM "Central/Pessoal/Targets Base/Metrics"
WHERE contains(string(Goal), this.file.name)
```

---
🔗 Aliases:
🏷️ Tags: #goal

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`
