## Architecture decisions and trade-offs:
- Chose to use the latest version of django, and keep things minimal, also tried to use built in libraries when possible - well supported, and common libraries like DRF.
- tradeoff: chose to condense to only one url (src_original) and add modifiers. this was one I thought on for a bit and was unsure which direction to take. but I am happy with the result.
- tradeoff: chose to split off photographer to a relation - same concept here.. I was unsure, but for showcasing how things can be refactored and architecting an early stage app, it is a good choice.
- tradeoff: attempting to keep within the 6 hours guideline, had to limit and hold back the scope on some of the things I wanted to do. felt like I tried to cover all testing/error handling well, but may have missed some things in the hurry of trying to do all of the broader goals, some specific details are sure to fall beteween the cracks.


## What features you implemented and why you prioritized them:

- common DRF patterns, all the typical CRUD endpoints you might see, as an assumption and expectation commonly seen (List(search+filter), Get(1), update, create, delete)
- splitting off photographer model was a decision I was debating and unsure of but happy that I did it.

- the drf-spectacular is really great, I love the redoc docs, this is my first time using that.

- using tools like django rest framework, drf-spectacular(api docs) black/isort, restql, django-filter, and django-extensions to speed up and implement common best practices.

- Added a fixture for the regular and admin user to make it easy to spin up the dev environment as a developer to being using the API
-- Added a way to bulk load a huge amount of photos to load test which was probably unnecessary in hindsight

- added Django RestSQL to try it, to give the ultimate flexibility in the returned json data

- custom management commands are a nice feature of django and I had a good excuse to use them here. 


## How to run the application and tests:

### django app structure notes

```
api          # project root  (READMEs, gitignore, requirements.txt, cfg for linters, etc)
api/api      # django app-wide configs (settings.py/urls.py, future home of staging/production configs, etc.)
api/photos   # photos api app

Generally you will want to always cd to the api project root to work with the django app, (running migrate commands, etc)

```


### virtualenv
using a virtualenv manager of your choice is recommended to isolate dependencies from other apps and ensure that this apps dependencies do not get unintentional additions from other apps on development machines

(use similar or your preference of a tool/process, this is just the easiest, built in way to do it)

I was using Windows, so my process was:

**in the root of the django project api/**

`python -m venv .venv`  # creates the venv in a hidden folder called .venv, which is gitignored

`source ./.venv/Scripts/activate` to activate the venv and the prompt should look like this if it works


```
$ source ./.venv/Scripts/activate
(.venv)   <----- this should appear in your terminal to show the virtual env is active!
i5@DESKTOP-KGT8FJV MINGW64 ~/webdev/backend-coding-interview/api (ryan-johnson)
```


### install dependencies
`pip install -r requirements.txt`

### basic change dependencies process
`pip install something`

`pip freeze > requirements.txt`

commit changes and explain what you added


### migrate the database
for local developing, using sqlite is fine for now
`python manage.py migrate`


### create superuser account (optional but recommended)
`python manage.py createsuperuser`

follow the prompts

### bootstrap user data
`python manage.py seed_users`

grab tokens for admin/regular user

to test in postman:  
add a header: "Authorization"
and its value: Token [pasted_token]

### run the development server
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


### view api documentation:

I think redoc is nicer, UI wise, for just reading, but swagger lets you make test responses right in the UI, so they are both pretty good.

Though, honestly, If I am reading, I'll be reading. I'll use postman to actually do my testing.

`http://localhost:8000/api/docs/redoc/`
`http://localhost:8000/api/docs/swagger/`


### generate/load the load test big csv file

clean the DB like above

adjust the number in generate_load_test_data.py to desired number of records.

assuming in the /api/api path in terminal:

`python photos/generate_load_test_data.py`

Use the alternate large data import script that uses raw SQL to efficiently import the large number of records in batches.

`python manage.py shell_plus`

type the following

`from photos.loadtest import load_data` #(press enter)

`load_data()` #(press enter)

Give it a few minutes to process. Should take 3-4 mins 

Be sure to delete the generated CSV and sqlite DB when done. 

I tried with 500,000 rows and 10 million..

500,000:  50-75ms response with 100 per page
10,000,000:  100-150ms response with 100 per page

(1 minute to generate the CSV if you do this...)
(~2 mins to import that csv into the SQLite tables)

Explore different data sizes, but at 10 million rows, CSV ends up being ~3 GB and the DB ~3GB


### Developer note: Formatting and linters

Black and isort are in the project. They could be configured to run automatically on saving files in your editor or in a pre-commit hook, but right now it needs to be run manually. Do this before commiting/PRs

To format all files below the root of the project api/, CD to that api/ working path:

`black format .`

`isort .`




## What you would add/change with more time:

More error handling checking, manual testing of each endpoint and trying to break things in unique ways like users will do. then adding fixes and test coverage for those scenarios

More testing of edge cases or different scenarios in tests. I last minute added some behaviors for filter/search and tried to throw in test cases quickly.

Missed adding tests to confirm that pagination works as expected but tested it manually (it does)

Do some performance and load testing with 10 million rows and possibly multiple clients hitting the API simultaneously. Record results and use tools like django silk to profile where things are  slow to make improvements for larger scale data set.

Make sure written (readme and automated swagger docs) documentation makes more sense and can be validated. Since swagger docs are autogenerated, I'm sure some details may be missed.

Implementing JWT tokens instead of plain token (assuming it will be used by frontend, its a standard these days) and focusing on security best practices and auditing the overall security of the entire app

More investigation into libraries to have quality of life improvements in working with generally everything in the code.

- trying to fix goofy things in the autogenerated documentation like these for object IDs:  (no negative IDs, the number range is just silly or useless to see there. I'd rather it read more minimalist)
    integer <int64> [ -9223372036854776000 .. 9223372036854776000 ]

I wanted to add a color categorizer upon import for fun and be able to search on average color, but it was not a priority, left that in helpers.py. it would be done on importing, classifying the average color into a new color field (red, orange, etc) so it can be indexed and filterable.

Productionizing the app:
- No storing of any sensitive secrets in git repository, use environment variables
- separation of local dev/staging/prod configs -> the local browsable api docs, should not be accessible outside of local dev environment.
- CORS headers settings and security for CSRF/etc. if APIs will be called from a frontend, will be a must.
- api result caching? not usually recommended, but could be considered
- easy to add versioning eike /api/v1/photos,  /api/v1/photographers
- throttling/rate limits




## Any assumptions you made:

Assumed to not complicate authentication and permissions too much and just use the user models and auth tools built into django and DRF. 

Assumed that we wanted to integrate with pexels specific data, but left things open to potentially be a more generic solution (multiple photo sources) with a pexels_id field and a generic photos model aside from that vendor specific field name.

Assumed the dataset for the imagined api was bigger than ten rows, so I simulated that to try to imagine the needs in a real world system with many photos, many users and many concurrent requests/load.

Assumed we wanted to be able to manage more than just viewing a listing of photos, simple filter and search capacity

Assumed that plain token authentication would be good for an MVP - wanted to be quick and simple and not overcomplicate
same for the way the user setup works, to use the built user models, permissions, groups, authorization, authentication, DRF authentication methods, etc, in with django will be good for an production API.


