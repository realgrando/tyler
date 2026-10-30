---
fields:
  - name: Director
    type: Input
    options:
      template: "{{director}}"
    path: ""
    id: zauu7S
  - name: Main Cast
    type: Input
    options:
      template: "{{main_actors}}"
    path: ""
    id: hWV5z4
  - name: Media_Type
    type: Input
    options:
      template: "{{media_type}}"
    path: ""
    id: OQJ4kK
  - name: Genres
    type: Input
    options:
      template: "{{genres}}"
    path: ""
    id: wbyEKo
  - name: ID
    type: Input
    options:
      template: "{{id}}"
    path: ""
    id: nA0rdP
  - name: Language
    type: Input
    options:
      template: "{{original_language}}"
    path: ""
    id: Mlumyk
  - name: Original_Title
    type: Input
    options:
      template: "{{original_title}}"
    path: ""
    id: IgZfDz
  - name: Popularity
    type: Input
    options:
      template: "{{popularity}}"
    path: ""
    id: w91ssh
  - name: Poster
    type: Input
    options:
      template: "{{poster_path}}"
    path: ""
    id: fGxScN
  - name: Prod_Company
    type: Input
    options:
      template: "{{production_companies}}"
    path: ""
    id: 3LAbhO
  - name: Prod_Country
    type: Input
    options:
      template: "{{production_countries}}"
    path: ""
    id: c6M7iM
  - name: Release
    type: Input
    options:
      template: "{{release_date}}"
    path: ""
    id: oxizmO
  - name: Title
    type: Input
    options:
      template: "{{title}}"
    path: ""
    id: QLf8CZ
  - name: Trailer
    type: Input
    options:
      template: "{{youtube_url}}"
    path: ""
    id: KVxTPS
  - name: Rating
    type: Cycle
    options:
      sourceType: ValuesList
      valuesList:
        "1": ⭐
        "2": ⭐⭐
        "3": ⭐⭐⭐
        "4": ⭐⭐⭐⭐
        "5": 🌟🌟🌟🌟🌟
    path: ""
    id: xhJuAr
  - name: Overview
    type: Input
    options:
      template: "{{overview}}"
    path: ""
    id: b6cKA6
  - name: Status
    type: Select
    options:
      sourceType: ValuesList
      valuesList:
        "1": To Watch
        "2": Watched
        "3": Listed
    path: ""
    id: xsS2Zh
version: "2.27"
limit: 20
mapWithTag: false
icon: package
tagNames:
filesPaths:
bookmarksGroups:
excludes:
extends: classBase
savedViews: []
favoriteView:
fieldsOrder:
  - xsS2Zh
  - b6cKA6
  - xhJuAr
  - KVxTPS
  - QLf8CZ
  - oxizmO
  - c6M7iM
  - 3LAbhO
  - fGxScN
  - w91ssh
  - IgZfDz
  - Mlumyk
  - nA0rdP
  - wbyEKo
  - OQJ4kK
  - hWV5z4
  - zauu7S
---
