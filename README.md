# Portfolio template — Django

Assignment 2: the static portfolio template from Assignment 1, rebuilt as a dynamic Django site with a database and one AI feature.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # optional: edit SECRET_KEY / DEBUG
python manage.py migrate
python manage.py loaddata seed
python manage.py runserver
```

Open http://127.0.0.1:8000/

Create an admin user to test the CRUD pages:

```bash
python manage.py createsuperuser
```

Then log in at `/accounts/login/` (or `/admin/`) and use **Writing → Write a post**. The database is already included with the 12 seed records, so `loaddata` is only needed on a fresh database.

Local demo account: `admin` / `admin12345` (development only — change it before deploying).

## Pages

| URL | Page |
| --- | --- |
| `/` | Home |
| `/about/` | About |
| `/projects/` | Project list with search and category filter |
| `/projects/<slug>/` | Project detail + AI recommendations |
| `/writing/` | Writing list |
| `/writing/<slug>/` | Post detail |
| `/writing/new/` | Create post (login required) |
| `/writing/<int:pk>/edit/` | Edit post (login required) |
| `/writing/<int:pk>/delete/` | Delete post (login required) |
| `/contact/` | Contact form |
| `/accounts/login/` | Login |
| `/admin/` | Django admin |

## Models

- `Category` — project category.
- `Project` — belongs to a category (`ForeignKey`).
- `Post` — optionally belongs to a project (`ForeignKey`).

The seed fixture contains 3 categories, 4 projects and 5 posts (12 records).

## AI module

`core/ai.py` recommends two related projects with **TF-IDF + cosine similarity** from scikit-learn. It is local, needs no API key, and the view catches failures so the project page still works if the model cannot run. Results appear under "Related work" with a match percentage.

## Design

The original Figma-ready design board is in `design/portfolio-figma.svg`. Import it into Figma to edit the six desktop frames. The developed site adds the dynamic search bar, post CRUD, login, messages and the AI recommendation section; these changes are documented in the report.

## Tests

```bash
python manage.py test
```

14 tests cover every public page, detail pages, search/filter, the 404 page, AI recommendations and failure handling, post CRUD with authentication, contact email, and the seed fixture.
