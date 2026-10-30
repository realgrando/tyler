---
Class: classPro
Venture: 
Priority: Normal
Status: inbox
Type: Idea
Created: 
Updated: 
Area: Profissional
---
<%*
const targetFolder = "Central/Profissional";
if (tp.file.folder(true) !== targetFolder) {
  await tp.file.move(`${targetFolder}/${tp.file.title}`);
}
_%>

> **Venture:** `=this.Venture` | **Type:** *`=this.Type`* | **Status:** *`=this.Status`* | **Priority:** *`=this.Priority`*

---

**📝 Notas e Conteúdo:**


---

**Artefatos, Atas & Notas Vinculadas**
```dataview
TABLE WITHOUT ID
  file.link AS "Nota / Artefato Filha",
  choice(Type, Type, "Document") AS "Tipo",
  choice(Status, Status, "—") AS "Status",
  dateformat(file.mtime, "dd/MM/yyyy") AS "Atualizado"
FROM "Central/Profissional"
WHERE (contains(string(Venture), this.file.name) OR contains(string(Project), this.file.name) OR contains(file.outlinks, this.file.link))
  AND file.name != this.file.name
SORT Type ASC, file.mtime DESC
```

---
🔗 Aliases:
🏷️ Tags: #profissional

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`
