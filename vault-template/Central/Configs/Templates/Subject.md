---
Created: 
Updated: 
Area: Study
---
<%*
// ============================================================
// 🏗️ SUBJECT CONSTRUCTOR (V6 - Isometric AI-First Mini-Hub)
// ============================================================

const vault = app.vault;
const ROOT_STUDY = "Central/Study";

const subjectName = await tp.system.prompt("Nome do Subject (Ex: Chess, Python):");
if (!subjectName) return; 

const allFolders = vault.getAllLoadedFiles()
    .filter(f => f instanceof tp.obsidian.TFolder && f.path.startsWith(ROOT_STUDY));
const folderPaths = allFolders.map(f => f.path);
folderPaths.unshift(ROOT_STUDY);

const parentPath = await tp.system.suggester((item) => item, folderPaths, true, "Localização (Esc para cancelar):");
if (!parentPath) return;

const newSubjectRoot = `${parentPath}/${subjectName}`;
const noteName = `${subjectName}.md`;
const notePath = `${newSubjectRoot}/${noteName}`;

let parentSubjectLink = "";
if (parentPath !== ROOT_STUDY) {
    const parts = parentPath.split("/");
    const idx = parts.lastIndexOf("Subjects");
    const pName = idx > 0 ? parts[idx - 1] : parts[parts.length - 1];
    parentSubjectLink = `"[[${pName}]]"`;
}

const subFolders = [
    "",
    "/Notes",
    "/Notes/Articles",
    "/Notes/Medias",
    "/References",
    "/References/Courses",
    "/References/External",
    "/Subjects"
];

for (const sub of subFolders) {
    const fullPath = `${newSubjectRoot}${sub}`;
    if (!vault.getAbstractFileByPath(fullPath)) {
        await vault.createFolder(fullPath);
    }
}

const content = `---
Class: classSubject
Status: in_progress
Parent: ${parentSubjectLink}
Difficulty: 3
inertia_ttl: 3
Created: ${tp.date.now("DD-MM-YYYY HH:mm")}
Updated: ${tp.date.now("DD-MM-YYYY HH:mm")}
Area: Study
tags:
  - study/${subjectName.toLowerCase().replace(/\\s/g, "-")}
  - academy
Aliases: []
---
📁 [[Academy]] | **Parent:** \`=this.Parent\` | **Status:** \`=this.Status\` | **Difficulty:** \`=this.Difficulty\`

**Roadmap & Concepts:**
- [ ] Essentials

---

\`\`\`dataviewjs
// 🏛️ ISOMETRIC SUBJECT MINI-HUB
const current = dv.current();
const root = current.file.folder;
const subjName = current.file.name;

const bar = (pct) => {
  const p = Math.max(0, Math.min(100, Number(pct) || 0));
  const f = Math.round(p / 10);
  return "█".repeat(f) + "░".repeat(10 - f) + " " + Math.round(p) + "%";
};

const statusRank = (st) => {
  const s = String(st || "").toLowerCase();
  if (s === "in_progress" || s === "reading") return 0;
  if (s === "paused") return 1;
  if (s === "to_read" || s === "inbox") return 2;
  return 3;
};

const hasSubj = (prop) => prop && String(prop).includes(subjName);
const inLegacyList = (listProp, itemName) => listProp && String(listProp).includes(itemName);

// 1. Sub-Subjects
const subFolder = \`\${root}/Subjects\`;
const subs = dv.pages(\`"\${subFolder}"\`)
  .where(p => {
    const rel = p.file.path.replace(subFolder + "/", "").split("/");
    return rel.length === 2 && rel[1] === rel[0] + ".md";
  })
  .sort(p => statusRank(p.Status), "asc");

if (subs.length > 0) {
  dv.table(
    ["Sub-Subject", "Status", "Difficulty"],
    subs.map(s => [s.file.link, s.Status ?? "—", s.Difficulty ?? "—"])
  );
}

// 2. Books & Courses (Bidirectional: Child FK or Parent Legacy Array + Folder Hierarchy)
const courses = dv.pages('"Central/Study"')
  .where(c => c.Class === "classCourse" && (c.file.folder.startsWith(root) || hasSubj(c.Subject) || inLegacyList(current.Courses, c.file.name)));

const books = dv.pages('"Central/Study/Literature/Subjects/Library"')
  .where(b => b.Class === "classBook" && (hasSubj(b.Subject) || inLegacyList(current.Books, b.file.name)));

const pipeline = [];
for (let c of courses) {
  const cur = Number(c.Current ?? c.LessonsDone ?? 0);
  const trg = Number(c.Target ?? c.LessonsTotal ?? 0);
  const pct = trg > 0 ? (cur / trg) * 100 : 0;
  pipeline.push({ link: c.file.link, type: "Course", status: c.Status ?? "—", prog: bar(pct), rank: statusRank(c.Status) });
}
for (let b of books) {
  const cur = Number(b.Current ?? 0);
  const trg = Number(b.Target ?? b.Pages ?? 0);
  const pct = trg > 0 ? (cur / trg) * 100 : (b.Status === "completed" ? 100 : 0);
  pipeline.push({ link: b.file.link, type: "Book", status: b.Status ?? "—", prog: bar(pct), rank: statusRank(b.Status) });
}
pipeline.sort((a, b) => a.rank - b.rank);

if (pipeline.length > 0) {
  dv.table(
    ["Resource", "Type", "Status", "Progress"],
    pipeline.map(r => [r.link, r.type, r.status, r.prog])
  );
}

// 3. Atomic Notes & Studies
const sysNames = new Set(["Notes", "References", "Courses", "Subjects", "Library", "Cinema", "Academy"]);
const notes = dv.pages('"Central/Study"')
  .where(p => {
    if (p.file.path === current.file.path) return false;
    if (["classSubject", "classCourse", "classBook", "classHub", "classPerson"].includes(p.Class)) return false;
    if (sysNames.has(p.file.name) || p.file.name === p.file.folder.split("/").pop()) return false;
    return p.file.folder.startsWith(root) || hasSubj(p.Subject);
  })
  .sort(p => p.file.mtime, "desc");

if (notes.length > 0) {
  dv.table(
    ["Note / Study", "Folder", "Updated"],
    notes.map(n => {
      const rel = n.file.folder.replace(root, "").replace(/^\\/+/, "") || "Root";
      return [n.file.link, rel, n.file.mtime ? n.file.mtime.toFormat("dd/MM/yy") : "—"];
    })
  );
}

// 4. Linked Goals
const goals = dv.pages('"Central/Pessoal/Targets Base/Goals"')
  .where(g => g.Class === "classGoal" && (hasSubj(g.Subject) || hasSubj(g.Project)))
  .sort(g => statusRank(g.Status), "asc");

if (goals.length > 0) {
  dv.table(
    ["Goal", "Scope", "Status", "Deadline"],
    goals.map(g => [g.file.link, g.Type ?? "—", g.Status ?? "—", g.Deadline ?? "—"])
  );
}
\`\`\`
`;

if (!vault.getAbstractFileByPath(notePath)) {
    await vault.create(notePath, content);
    new Notice(`✅ Subject "${subjectName}" criado!`);
    await new Promise(resolve => setTimeout(resolve, 100));
    await app.workspace.openLinkText(notePath, "", true);
} else {
    new Notice(`❌ O Subject "${subjectName}" já existe!`);
}
%>
