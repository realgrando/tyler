---
Class: classGoal
Type: weekly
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
const targetFolder = "Central/Pessoal/Targets Base/Goals/Weekly";
const newPath = `${targetFolder}/${tp.file.title}`;

if (tp.file.path !== newPath) {
  await tp.file.move(newPath);
}
%>

> **Type:** `=this.Type` | **Status:** *`=this.Status`* | **Subject:** `=this.Subject` | **Venture:** `=this.Venture`
> **Creation:** *`=this.Creation`* | **Deadline:** *`=this.Deadline`* | **Pilar:** `=this.Pillar` | **Difficulty:** `=this.Difficulty`

---

⚡**Description:**

- [ ]  .

---
🔗 Aliases:
🏷️ Tags: #goal

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`
