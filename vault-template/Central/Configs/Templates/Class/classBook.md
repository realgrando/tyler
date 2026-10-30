---
fields:
  - name: Subject
    type: MultiFile
    options:
      dvQueryString: |
        dv.pages('"Central/Study"').where(p => p.Class === "classSubject")
    path: ""
    id: wGRvPK
  - name: Author
    type: Input
    options:
      template: "{{author}}"
    path: ""
    id: Y4819w
  - name: Format
    type: Select
    options:
      sourceType: ValuesList
      valuesList:
        "1": Phisic
        "2": Epub
        "3": Audible
        "4": PDF
    path: ""
    id: NjYx6O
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
    id: bkDiff
  - name: Current
    type: Number
    options: {}
    path: ""
    id: E84bkH
  - name: Target
    type: Number
    options:
      template: "{{totalPages}}"
    path: ""
    id: 0jsVo2
  - name: Progress
    type: Formula
    options:
      autoUpdate: true
      formula: Math.round((current.Current || 0) / (current.Target || current.Pages || 1) * 100) + "%"
    path: ""
    id: fSgdQY
  - name: Rating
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
    id: gHdiAY
  - name: Cover
    type: Input
    options:
      template: "{{coverUrl}}"
    path: ""
    id: 1w9FUR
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
  - wGRvPK
  - Y4819w
  - NjYx6O
  - bkDiff
  - E84bkH
  - 0jsVo2
  - fSgdQY
  - gHdiAY
  - 1w9FUR
Created: 13-04-2026 19:22
Updated: 29-10-2026 18:36
Area: Configs
---
