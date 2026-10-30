---
Class: classThought
Category: 
Status: 
Tags: 
People: 
created: <% tp.file.creation_date("DD-MM-YYYY") %>
Created: 
Updated: 
Area: Pessoal
---
<%* const target = "Central/Pessoal/Thoughts"; if (tp.file.folder(true) !== target) { await tp.file.move(`${target}/${tp.file.title}`); } %>

<%*
// ⚙️ CONFIGURAÇÃO DE ROTEAMENTO
// Defina abaixo a pasta de destino para este template específico
const pastaDestino = "Central/Pessoal/1. Inbox"; 

if (tp.file.folder(true) !== pastaDestino) {
    await tp.file.move(`${pastaDestino}/${tp.file.title}`);
}
%>

📁 Source: [[Thoughts]] 
**Category:** `=this.Category` 

---

💭 Where's my mind?

---
🔗 Aliases:
🏷️ Tags: #personal

⚙️ Created at: `=this.Created`
🔄 Last Update: `=this.Updated`
📁 Note Area: `=this.Area`

