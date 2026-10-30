---
Class: classPerson
Subjects: 
Role: 
Born: 
Died: 
Natinality: 
Created: 
Updated: 
Area: Study
---

> [!abstract] **Perfil & Vínculos**
> **Role:** `=this.Role` | **Subjects:** `=this.Subjects` | **Born:** `=this.Born` — **Died:** `=this.Died`

---

**Vínculos Estruturais (Obras, Cursos, Projetos & Notas)**
```dataview
TABLE WITHOUT ID
  file.link AS "📚 Obras / Livros na Library",
  Status AS "Status",
  Progress AS "Progresso",
  Rating AS "Rate"
FROM "Central/Study/Literature/Subjects/Library"
WHERE contains(string(Author), this.file.name) OR contains(file.outlinks, this.file.link)
SORT Status ASC, file.name ASC
```

```dataviewjs
// VÍNCULOS ESTRUTURAIS (EXCLUINDO DIÁRIOS E TEMPLATES)
const current = dv.current();
const personName = current.file.name;
const personPath = current.file.path;

const checkProp = (prop) => prop && String(prop).includes(personName);

const structuralNotes = dv.pages()
  .where(p => {
    if (p.file.path === personPath) return false;
    if (p.file.path.startsWith("Central/Configs/Templates")) return false;
    if (p.file.path.startsWith("Central/Pessoal/Journal")) return false;
    if (p.file.path.startsWith("Central/Study/Literature/Subjects/Library")) return false;

    if (checkProp(p.Author) || checkProp(p.People) || checkProp(p.Person)) return true;
    if (p.file.outlinks && p.file.outlinks.some(l => l.path === personPath || l.path.endsWith("/" + personName + ".md"))) {
      return true;
    }
    return false;
  })
  .sort(p => p.file.mtime, 'desc');

if (structuralNotes.length === 0) {
  dv.paragraph(`_Nenhuma nota estrutural (projetos, aulas ou ensaios) vinculada a ${personName}._`);
} else {
  const simplifyFolder = (folder) => {
    const parts = folder.split("/");
    return parts.length > 2 ? parts.slice(-2).join(" / ") : folder;
  };
  dv.table(
    ["Nota / Projeto / Aula", "Classe / Tipo", "Contexto"],
    structuralNotes.map(p => [
      p.file.link,
      p.Type ?? p.Class ?? "Note",
      simplifyFolder(p.file.folder)
    ])
  );
}
```

---

**Rastro Temporal no Diário**
```dataview
TABLE WITHOUT ID
  file.link AS "Daily / Periodic Note",
  dateformat(file.ctime, "dd/MM/yyyy") AS "Data"
FROM "Central/Pessoal/Journal"
WHERE contains(file.outlinks, this.file.link) OR contains(string(People), this.file.name)
SORT file.ctime DESC
LIMIT 10
```

---
🔗 Aliases:
🏷️ Tags: #person #academy

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`
