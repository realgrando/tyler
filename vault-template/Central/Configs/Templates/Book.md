---
Class: classBook
Status: inbox
Subject: []
Author: "[[{{author}}]]"
Format: Phisic
Difficulty: 3
Current: 0
Target: {{totalPage}}
Progress: 0%
Rating: 
Cover: {{coverUrl}}
inertia_ttl: 3
Created: {{DATE:DD-MM-YYYY HH:mm}}
Updated: {{DATE:DD-MM-YYYY HH:mm}}
Area: Study
tags:
  - book
  - academy
Aliases: []
---

<%* if (tp.frontmatter.Cover && tp.frontmatter.Cover.trim() !== "") { tR += `![cover|150](${tp.frontmatter.Cover})` } %>

📁 [[Library]] | **Subject:** `=this.Subject` | **Status:** `=this.Status` | **Progress:** `=this.Progress` (`=this.Current`/`=this.Target`) | **Rating:** `=this.Rating`

**What I Get About This Book?**
**Principal Highlight:**

---

```dataviewjs
const current = dv.current();
const bookName = current.file.name;
const bookPath = current.file.path;
const checkProp = (prop) => prop && String(prop).includes(bookName);

const linkedNotes = dv.pages()
  .where(p => {
    if (p.file.path === bookPath) return false;
    if (p.file.path.startsWith("Central/Configs/Templates")) return false;
    if (p.file.path.startsWith("Central/Pessoal/Journal")) return false;
    if (["classSubject", "classBook", "classHub"].includes(p.Class)) return false;
    if (checkProp(p.Book) || checkProp(p.Books) || checkProp(p.References)) return true;
    if (p.file.outlinks && p.file.outlinks.some(l => l.path === bookPath || l.path.endsWith("/" + bookName + ".md"))) return true;
    return false;
  })
  .sort(p => p.file.ctime, "asc");

if (linkedNotes.length > 0) {
  dv.table(
    ["Note / Chapter", "Context", "Updated"],
    linkedNotes.map(p => [
      p.file.link,
      p.file.folder.split("/").slice(-2).join("/"),
      p.file.mtime ? p.file.mtime.toFormat("dd/MM/yy") : "—"
    ])
  );
}
```
