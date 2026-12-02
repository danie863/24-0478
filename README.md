# Cedar Grove — School Registration

A small Flask web app for registering school students and their next of kin. Registrations are stored in SQLite.

## Features

- Registration form for student (full name, last name, admission number) and next of kin (first name, full name, phone)
- SQLite persistence with unique admission numbers
- Required-field validation and basic phone checks
- Success feedback after a successful submit
- Simple list page of registered students

## Requirements

- Python 3.10+
- pip

## Run locally

```bash
# from the repository root
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

- Register: `/`
- Students list: `/students`

The SQLite database file `registrations.db` is created automatically next to `app.py` on first run (ignored by git).

## Project layout

```
app.py                 # Flask routes, validation, SQLite helpers
templates/             # HTML pages
static/css/style.css   # Styles
requirements.txt
```
