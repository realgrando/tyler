---
fields:
  - name: Subject
    type: MultiFile
    options:
      dvQueryString: |
        dv.pages('"Central/Study"').where(p => p.Class === "classSubject")
    path: ""
    id: RGR9aD
  - name: Author
    type: MultiFile
    options: {}
    path: ""
    id: n443xK
  - name: Format
    type: Select
    options:
      sourceType: ValuesList
      valuesList:
        "1": Video
        "2": Text
        "3": Mixed
        "4": Repo
    path: ""
    id: QBdVz1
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
    id: OPlW1j
  - name: Current
    type: Number
    options: {}
    path: ""
    id: j60cfi
  - name: Target
    type: Number
    options: {}
    path: ""
    id: tUMt8v
  - name: Progress
    type: Formula
    options:
      autoUpdate: true
      formula: Math.round((current.Current || current.LessonsDone || 0) / (current.Target || current.LessonsTotal || 1) * 100) + "%"
    path: ""
    id: crsPrg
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
  - RGR9aD
  - n443xK
  - QBdVz1
  - OPlW1j
  - j60cfi
  - tUMt8v
  - crsPrg
Created: 13-04-2026 19:22
Updated: 29-10-2026 18:36
Area: Configs
---
