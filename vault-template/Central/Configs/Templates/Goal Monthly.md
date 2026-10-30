---
Class: classGoal
Type: monthly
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
const targetFolder = "Central/Pessoal/Targets Base/Goals/Monthly";
if (tp.file.folder(true) !== targetFolder) {
  await tp.file.move(`${targetFolder}/${tp.file.title}`);
}
_%>

> **Type:** `=this.Type` | **Status:** *`=this.Status`* | **Subject:** `=this.Subject` | **Venture:** `=this.Venture`
> **Creation:** *`=this.Creation`* | **Deadline:** *`=this.Deadline`* | **Pilar:** `=this.Pillar` | **Difficulty:** `=this.Difficulty`

---

⚡**Description:**

**why is important?**
**how know finish?**

- [ ] . 
---

🔗 Aliases:
🏷️ Tags: #goal

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`
