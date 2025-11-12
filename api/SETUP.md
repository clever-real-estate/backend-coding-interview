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


### migrate the database
for local developing, using sqlite is fine for now
`python manage.py migrate`


### create superuser account
`python manage.py createsuperuser`

follow the prompts

### check that the app is runnable
`python manage.py runserver`

test in browser/login at localhost:8000/admin with your superuser creds

### Import photos

`python manage.py import_photos --file photos.csv`

view output of command and in django admin to see the data


### my process to reset db and start over from scratch

1. kill running server process
2. delete db.sqlite3
3. repeat the above steps from migrate onward


### run all tests

`python manage.py test`


### generate/load the load test big csv file

clean the DB like above

adjust the number in generate_load_test_data.py to desired number of records.

assuming in the /api/api path in terminal:

`python photos/generate_load_test_data.py`

Use the special data import script that drops to raw SQL and efficiently adds the huge dataset

`python manage.py shell_plus`

type the following

`from photos.loadtest import load_data` #(press enter)

`load_data()` #(press enter)

Give it a few minutes to process. Should take 3-4 mins 

Be sure to delete the generated CSV and sqlite DB when done. 

I tried with 500,000 rows and 10 million..

500,000:  50-75ms response with 100 per page
10,000,000:  150-200ms response with 100 per page

(1 minute to generate the CSV if you do this...)
(~2 mins to import that csv into the SQLite tables)

Explore different data sizes, but at 10 million rows, CSV ends up being ~3 GB and the DB ~3GB



### django app structure notes

api -- project root  (top-level: READMEs, gitignore, requirements.txt, any dev-environment type things or configuration for linters, etc)
   api -- django top level app configuration details (settings.py/urls.py, future home of staging/production configs, etc.)
   photos -- photos api app
