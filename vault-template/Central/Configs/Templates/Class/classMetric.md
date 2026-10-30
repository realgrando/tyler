---
fields:
  - name: Goal
    type: File
    options:
      dvQueryString: |
        dv.pages('"Central/Pessoal/Targets Base/Goals"').where(p => p.Class === "classGoal")
    path: ""
    id: mtGoal
  - name: Subject
    type: File
    options:
      dvQueryString: |
        dv.pages('"Central/Study"').where(p => p.Class === "classSubject")
    path: ""
    id: mtSubj
  - name: Venture
    type: File
    options:
      dvQueryString: |
        dv.pages('"Central/Profissional"').where(p => p.Type === "Venture" || p.Type === "Project")
    path: ""
    id: mtVent
  - name: Current
    type: Number
    options: {}
    path: ""
    id: mtCurr
  - name: Target
    type: Number
    options: {}
    path: ""
    id: mtTarg
  - name: Progress
    type: Formula
    options:
      autoUpdate: true
      formula: Math.round((current.Current || 0) / (current.Target || 1) * 100) + "%"
    path: ""
    id: mtProg
  - name: Deadline
    type: Date
    options:
      dateShiftInterval: 1 day
      dateFormat: DD-MM-YYYY
      defaultInsertAsLink: false
      linkPath: ""
    path: ""
    id: mtDead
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
  - mtGoal
  - mtSubj
  - mtVent
  - mtCurr
  - mtTarg
  - mtProg
  - mtDead
Created: 13-04-2026 19:22
Updated: 29-10-2026 18:36
Area: Configs
---
