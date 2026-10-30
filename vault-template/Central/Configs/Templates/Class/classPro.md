---
fields:
  - name: Type
    type: Select
    options:
      sourceType: ValuesList
      valuesList:
        "1": Venture
        "2": Project
        "3": Strategy
        "4": Process
        "5": Document
        "6": Meeting
        "7": Client
        "8": Idea
        "9": Reference
    path: ""
    id: umGE7M
  - name: Venture
    type: File
    options:
      dvQueryString: |
        dv.pages('"Central/Profissional"').where(p => {
            if (p.Class !== "classPro" && p.Class !== "classVenture") return false;
            let type = p.Type ? String(p.Type).toLowerCase() : "";
            return type === "venture" || type === "project";
        })
    path: ""
    id: 9CWkAm
  - name: Priority
    type: Select
    options:
      sourceType: ValuesList
      valuesList:
        "1": High
        "2": Normal
        "3": Low
    path: ""
    id: ubEEIJ
version: "3.0"
limit: 20
mapWithTag: false
icon: package
tagNames:
filesPaths:
bookmarksGroups:
excludes:
extends: classTracked
savedViews: []
favoriteView:
fieldsOrder:
  - umGE7M
  - 9CWkAm
  - ubEEIJ
Created: 13-04-2026 19:22
Updated: 29-10-2026 18:36
Area: Configs
---
