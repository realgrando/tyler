---
fields:
  - name: Parent
    type: File
    options:
      dvQueryString: |
        dv.pages('"Central/Study"').where(p => p.Class === "classSubject")
    path: ""
    id: sbjP01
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
    id: dCAXcG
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
  - sbjP01
  - dCAXcG
Created: 13-04-2026 19:22
Updated: 29-10-2026 18:36
Area: Configs
---
