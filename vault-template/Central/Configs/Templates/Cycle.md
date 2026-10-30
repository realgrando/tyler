---
Class: classCycles
Current:
Start: <% tp.date.now('DD-MM-YYYY') %>
End:
Target:
Goals:
Metrics:
Monday:
Tuesday:
Wednesday:
Thursday:
Friday:
Saturday:
Sunday:
Diet:
Calories:
Macros:
Water:
Created: 
Updated: 
Area: Journal
node_size: 30
---

<%*
const targetFolder = "Central/Pessoal/Cycles";
const newPath = `${targetFolder}/${tp.file.title}`;

if (tp.file.folder(true) !== targetFolder) {
  await tp.file.move(newPath);
}
%>

**Period:** `=this.Start` → `=this.End`  
**Current Cycle:** `=this.Current`  
**Targets** `=this.Target`  

---

## Base Routine
> **Objective:** 

---

## Workouts & Nutri
> **Objective:** 
> Seg: 
> Ter: 
> Qua: 
> Qui: 
> Sex: 
> Sab: 


---
## Studies
> **Objective:** 
> 
> **Idiomas:** 
> 
> **Leitura:. 
> 
> **Faculdade:** 
>
> **Matemática:** 

---

## Professional
> **Objective:** 


---
🔗 Aliases:
📁 Area: [[Cycles]]
🏷️ Tags: #journal

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`