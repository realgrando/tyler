---
Class: classMovie
Title: {{title}}
Original_Title: {{original_title}}
Director: [{{director}}]
Main_Cast: {{main_actors}}
Genres: {{genres}}
Language: {{original_language}}
Release: {{release_date}}
Poster: {{poster_path}}
Prod_Company: {{production_companies}}
Prod_Country: {{production_countries}}
Popularity: {{popularity}}
Media_Type: {{media_type}}
ID: {{id}}
Trailer: {{youtube_url}}
Overview: {{overview}}
Status: 
Watched: {{DATE:DD-MM-YYYY HH:mm:ss}}
Rating:
Created: 
Updated: 
Main Cast: 
Area: Pessoal
---

<%* if (tp.frontmatter.Poster && tp.frontmatter.Poster.trim() !== "") { tR += `![poster|200](${tp.frontmatter.Poster})` } %>

📁 Cinema: [[Central/Study/Cinema/Cinema|All Movies]]
**What I Get About This Movie?**
**Principal Notes:**

---

## 🎞 Movie Infos
> **Director:** `=this.Director`  
> **Year:** `=this.Release`  
> **Popularity:** `=this.Popularity`  
> **Genres:** `=this.Genres`  
> **Language:** `=this.Language`  
> **Cast:** `=this.Main_Cast`  
> **Country:** `=this.Prod_Country`
> **Status:** `=this.Status`  
> **Watched:** `=this.Watched`  
> **Rating:** `=this.Rating`  

---

**🧠 Overview**
`=this.Overview`

---

>[!quote] 🗂 Derivated Notes
>```dataviewjs
> const current = dv.current().file.path;
> 
> // pastas desnecessárias
> const skip = new Set([
>   "Notes", "Note",
>   "Books", "Book",
>   "References", "Reference",
>   "Articles", "Article",
>   "Courses", "Course",
>   "Medias", "Media",
>   "Videos", "Audios",
>   "Movies", "Movie"
> ]);
> 
> function getAreaPair(path) {
>   if (!path) return ["", ""];
>   const parts = path.split("/");
>   const cleaned = [];
>   for (let i = 0; i < parts.length; i++) {
>     if (!skip.has(parts[i])) cleaned.push(parts[i]);
>   }
>   const subject = cleaned[cleaned.length - 2] || cleaned[cleaned.length - 1] || "";
>   const subSubject = cleaned[cleaned.length - 1] || "";
>   return [subject, subSubject];
> }
> 
> const notes = dv.pages('"Central/Study"')
>   .where(p =>
>     p.file.outlinks &&
>     p.file.outlinks.some(l => l.path === current)
>   );
> 
> dv.table(
>   ["Note", "Folder", "Sub"],
>   notes.map(p => {
>     const [subject, subSubject] = getAreaPair(p.file.folder);
>     return [p.file.link, subject, subSubject];
>   })
> );
>```

---
🔗 Aliases:
🏷️ Tags: #movie #culture 

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`