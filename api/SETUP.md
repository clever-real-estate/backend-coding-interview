# app setup instructions

### virtualenv
using a virtualenv manager of your choice is recommended to isolate dependencies from other apps and ensure that this apps dependencies do not get unintentional additions from other apps on development machines

my process was --
in the root of the django project api/*
`python -m venv .venv`  # hidden folder called .venv
which is gitignored
`source ./.venv/Scripts/activate` to activate the venv and the prompt should look like this if it works

(use similar or your preference of a tool/process, this is just the easiest, built in way to do it)

$ source ./.venv/Scripts/activate
(.venv)   <----- this should appear in your terminal to show the virtual env is active!
i5@DESKTOP-KGT8FJV MINGW64 ~/webdev/backend-coding-interview/api (ryan-johnson)



### install dependencies
`pip install -r requirements.txt`

### basic change dependencies process
`pip install something`

`pip freeze > requirements.txt`

commit changes and explain what you added


### create superuser account
`python manage.py createsuperuser`

follow the prompts

### migrate the database
for local developing, using sqlite is fine for now
`python manage.py migrate`

### check that the app is runnable
`python manage.py runserver`

test in browser/login at localhost:8000/admin with your superuser

### Import photos

`python manage.py import_photos photos.csv`




### django app structure notes

api -- project root  (top-level: READMEs, gitignore, requirements.txt, any dev-environment type things or configuration for linters, etc)
   api -- django top level app configuration details (settings.py/urls.py, future home of staging/production configs, etc.)
   photos -- photos api app
