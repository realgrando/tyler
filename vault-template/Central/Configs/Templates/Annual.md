---
year: <% tp.date.now("YYYY") %>
collection: annual
Created: 
Updated: 
Link: ""
node_size: 60
---

**Years Intention:**...
**The Year:**...
[[Journal]]

----

```dataview
TABLE WITHOUT ID file.link AS "Meta Anual", status AS "Status", deadline AS "Deadline", difficulty AS "Difficulty"
FROM "Central/Pessoal/Targets Base/Goals"
WHERE (lower(string(type)) = "annual" OR type = "Anual") AND Year = this.year
```

```dataview
TABLE WITHOUT ID file.link AS "Métrica", Current AS "Current", Target AS "Target", Progress AS "%", Goal AS "Goal"
FROM "Central/Pessoal/Targets Base/Metrics"
WHERE Year = this.year
```

> [!quote] Months
>```dataviewjs
>const yearFolder = dv.current().file.folder;
>
>const months = dv.pages()
  >.where(p =>
 >   p.file.folder.startsWith(yearFolder + "/")
 >   && !p.file.folder.includes("Week-")
 >   && /[a-z]+-\d{2}$/i.test(p.file.name)
 > )
>  .sort(p => p.file.name);
>dv.list(months.map(m => m.file.link))
>```
```dataviewjs
const yearFolder = dv.current().file.folder;

const months = dv.pages()
  .where(p =>
    p.file.folder.startsWith(yearFolder + "/")
    && !p.file.folder.includes("Week-")
    && /[a-z]+-\d{2}$/i.test(p.file.name)
  )
  .sort(p => p.file.name);
dv.list(months.map(m => m.file.link))
```

---
##### Books of This Year

##### Created This Year
```dataviewjs 
const y = Number(dv.current().year) || Number(dv.current().file.name.slice(0,4));

const created = dv.pages()
  .where(p => p.file.ctime.year === y)
  .sort(p => p.file.ctime, 'desc');

dv.list(created.map(p => `${p.file.link} — ${p.file.ctime.toFormat("dd/LL HH:mm")}`));

```


---
🔗 Aliases:  
🏷️ Tags: #journal 

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`