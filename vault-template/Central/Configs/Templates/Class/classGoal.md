---
fields:
  - name: Type
    type: Select
    options:
      sourceType: ValuesList
      valuesList:
        "1": annual
        "2": quarterly
        "3": monthly
        "4": weekly
    path: ""
    id: 9Y8WXK
  - name: Pillar
    type: Select
    options:
      sourceType: ValuesList
      valuesList:
        "1": Intelectual
        "2": Health
        "3": Professional
        "4": Personal
        "5": Religion
    path: ""
    id: MMYZDK
  - name: Subject
    type: File
    options:
      dvQueryString: |
        dv.pages('"Central/Study"').where(p => p.Class === "classSubject")
    path: ""
    id: sbjG01
  - name: Venture
    type: File
    options:
      dvQueryString: |
        dv.pages('"Central/Profissional"').where(p => p.Type === "Venture" || p.Type === "Project" || p.Class === "classVenture")
    path: ""
    id: vntG01
  - name: Linked Goal
    type: File
    options:
      dvQueryString: |-
        dv.pages('"Central/Pessoal/Targets Base/Goals"')
            .where(p => {
                if (p.Class !== "classGoal") return false;
                let status = p.Status ? String(p.Status).toLowerCase() : "";
                if (!["active", "in_progress"].includes(status)) return false;
                let curType = current.Type ? String(current.Type).toLowerCase() : "";
                let targetType = p.Type ? String(p.Type).toLowerCase() : "";
                if (curType === "weekly") return targetType === "monthly";
                if (curType === "monthly") return (targetType === "anual" || targetType === "annual");
                return false;
            })
    path: ""
    id: Hygrpq
  - name: Deadline
    type: Date
    options:
      dateShiftInterval: 1 day
      dateFormat: DD-MM-YYYY
      defaultInsertAsLink: false
      linkPath: ""
    path: ""
    id: 0fHple
  - name: Difficulty
    type: Select
    options:
      sourceType: ValuesList
      valuesList:
        "1": "1"
        "2": "2"
        "3": "3"
        "4": "4"
        "5": "5"
    path: ""
    id: hk0SeZ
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
  - 9Y8WXK
  - MMYZDK
  - sbjG01
  - vntG01
  - Hygrpq
  - 0fHple
  - hk0SeZ
Created: 13-04-2026 19:22
Updated: 29-10-2026 18:36
Area: Configs
---
