---
Class: classMetric
Metric: 
Goal: 
Target: 
Current: 
Status: in_progress
Progress: NaN%
Year: <% tp.date.now("YYYY") %>
Creation: <% tp.date.now("DD-MM-YYYY") %>
Deadline:
DoneAt: Not Done
Created: 
Updated: 
Area: Goals
---
<%*
// Define a pasta de destino
const targetFolder = "Central/Pessoal/Targets Base/Metrics";
const newPath = `${targetFolder}/${tp.file.title}`;

// Move o arquivo se ele não estiver na pasta certa
if (tp.file.folder(true) !== targetFolder) {
  await tp.file.move(newPath);
}
%>


> **Year:** *`=this.Year`*
> **Status:** *`=this.Status`*  
> **Creation:** *`=this.Creation`*
> **Deadline:** *`=this.Deadline`*
> **Progress:** `=this.Progress`
> **Done At:** `=this.DoneAt`

---

**Description:**

---

**which goals gonna impact?**
`=this.Goal` 

---

🔗 Aliases:
🏷️ Tags: #goal

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`