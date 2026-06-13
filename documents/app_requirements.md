# School register app

## Description
This is an application solely created for Playwright testing trening. It contains bugs created on purpose and should not be used as an produkction application.

## Requirements
1. Application should consist of 3 elements:
    - backend: CRUD application written in Python Fast API
    - frontend: Web UI written in React + CSS
    - SQL database
2. API should be authenticated with basic auth and have role bazed authorization. Expected roles:
    - admin: have all permissions ()
    - teacher: have permissions for adding/modifying grades, attendance, homework, notes. This role should only have access to classes it is assigned to.
    - parent: have read only permissions, have access only to grades of his children
3. 
4. It should be possible to run application in two modes: bugged and fixed
5. Implemented bugs should be in both API and UI
    examples: 
    - frontend: edit option is not blocked for parent account; teacher cannot switch between classes
    - backend: teacher have access other classes; parent user can remove grade; can't add two users with the same name and surname
6. App should be run in docker