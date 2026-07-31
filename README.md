# Expense_tracker
# Smart Expense Tracker API

A REST API for managing personal expenses, built with Python and Flask.
Data is stored in memory and persisted to a local JSON file (`expenses.json`) —
no database required.

## Features

- Add an expense (`id`, `title`, `amount`, `category`, `date`)
- View all expenses
- Filter expenses by category
- Calculate total expenses (overall, by a single category, or grouped by category)
- Search expenses by keyword (matches title or category) — **bonus feature**
- Delete an expense

## Project structure

```
your-repo/
  README.md
  AI_NOTES.md
  requirements.txt
  src/
    app.py         # Flask app (application factory + all routes)
  tests/
    test_app.py    # pytest test suite
```

## Requirements

- Python 3.9+
- pip

## Install dependencies

From the repo root:

```bash
pip install -r requirements.txt
```

## Run the server

From the repo root:

```bash
python src/app.py
```

The server starts on `http://127.0.0.1:5000`. It will create `expenses.json`
in the current working directory the first time an expense is added, and
reload it automatically on the next startup.

## Run the tests

From the repo root:

```bash
python -m pytest tests/ -v
```

Tests use Flask's test client and a temporary JSON file per test (via
`pytest`'s `tmp_path` fixture), so running them never touches or overwrites
your real `expenses.json`.

## API reference

### Add an expense
```
POST /expenses
Content-Type: application/json

{
  "title": "Coffee",
  "amount": 4.5,
  "category": "Food",
  "date": "2026-07-31"
}
```
Returns `201` with the created expense (including a generated `id`), or
`400` with an `error` message if a field is missing/invalid.

### View all expenses
```
GET /expenses
```

### Filter by category
```
GET /expenses?category=Food
```

### Totals
```
GET /expenses/total                       -> overall total
GET /expenses/total?category=Food          -> total for one category
GET /expenses/total?group_by=category      -> totals broken down by category
```

### Search (bonus)
```
GET /expenses/search?q=coffee
```
Case-insensitive partial match against `title` and `category`.

### Delete an expense
```
DELETE /expenses/<id>
```
Returns `200` on success, `404` if the id doesn't exist.

## Notes

- `date` must be in `YYYY-MM-DD` format.
- `amount` must be a non-negative number.
- The dev server (`app.run(debug=True)`) is for local development only, per
  Flask's own warning in the console output — not intended for production.
