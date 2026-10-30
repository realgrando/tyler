---
Created:
Updated: 
Area: Study
---
<%*
// ============================================================
// 🎓 COURSE CONSTRUCTOR (V6 - Isometric AI-First)
// ============================================================

const vault = app.vault;
const ROOT_STUDY = "Central/Study";

const courseName = await tp.system.prompt("Nome do Curso (Ex: Python Masterclass):");
if (!courseName) return;

const allFolders = vault.getAllLoadedFiles()
    .filter(f => f instanceof tp.obsidian.TFolder && f.path.startsWith(ROOT_STUDY));

const parentSubject = await tp.system.suggester(
    (f) => f.path, 
    allFolders, 
    true, 
    "A qual Subject este curso pertence? (Esc cancela)"
);

if (!parentSubject) return;

const coursesRoot = `${parentSubject.path}/References/Courses`;
const newCoursePath = `${coursesRoot}/${courseName}`;
const lessonsPath = `${newCoursePath}/Lessons`;
const notePath = `${newCoursePath}/${courseName}.md`;

async function ensureFolder(path) {
    if (!vault.getAbstractFileByPath(path)) {
        await vault.createFolder(path);
    }
}

await ensureFolder(coursesRoot);
await ensureFolder(newCoursePath);
await ensureFolder(lessonsPath);

const content = `---
Class: classCourse
Status: in_progress
Subject:
  - "[[${parentSubject.name}]]"
Author: 
Format: Video
Difficulty: 3
Current: 0
Target: 10
Progress: 0%
inertia_ttl: 3
Created: ${tp.date.now("DD-MM-YYYY HH:mm")}
Updated: ${tp.date.now("DD-MM-YYYY HH:mm")}
Area: Study
tags:
  - course
  - academy
Aliases: []
---
📁 \`=this.Subject\` | [[Academy]] | **Status:** \`=this.Status\` | **Progress:** \`=this.Progress\` (\`=this.Current\`/\`=this.Target\`) | **Difficulty:** \`=this.Difficulty\`

🎯 **Objetivo do Curso:** 

---

\`\`\`dataviewjs
const current = dv.current();
const cName = current.file.name;
const lessonsFolder = current.file.folder + "/Lessons";

const lessons = dv.pages('"Central/Study"')
  .where(p => p.file.path !== current.file.path && (p.file.folder === lessonsFolder || (p.Course && String(p.Course).includes(cName))))
  .sort(p => p.file.ctime, "asc");

if (lessons.length > 0) {
  dv.table(
    ["Lesson", "Status", "Created"],
    lessons.map(l => [l.file.link, l.Status ?? "—", l.file.ctime ? l.file.ctime.toFormat("dd/MM/yy") : "—"])
  );
}
\`\`\`
`;

if (!vault.getAbstractFileByPath(notePath)) {
    await vault.create(notePath, content);
    new Notice(`✅ Curso "${courseName}" criado em ${parentSubject.name}!`);
    await new Promise(r => setTimeout(r, 100));
    await app.workspace.openLinkText(notePath, "", true);
} else {
    new Notice("❌ Esse curso já existe!");
}
%>
