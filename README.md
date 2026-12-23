# PyAnalytics - Expense Tracker (Week 3: SQLite + CLI)

A command-line expense tracker built with Python, SQLite, CSV and `argparse` for the SkillMe Python Internship Week 3 task: **Save to SQLite and Handle Errors**.

## Features
- Import CSV expense records into SQLite.
- Skip duplicate records safely using a database `UNIQUE` constraint.
- Add, list, summarize and delete expenses.
- Filter lists and summaries by month (`YYYY-MM`).
- Validate dates, categories, descriptions and amounts.
- Report invalid CSV rows with line numbers while continuing valid imports.
- Export the database to CSV.
- Use parameterized SQL queries (`?` placeholders).
- Display friendly errors without Python tracebacks.

## Project structure
```text
PyAnalytics-Expense-Tracker/
├── main.py
├── tracker.py
├── db.py
├── storage.py
├── README.md
├── .gitignore
└── data/
    └── expenses.csv
```

## Requirements
Python 3.9 or later. All dependencies are from the Python standard library.

## Run
```bash
python main.py --help
python main.py import data/expenses.csv
python main.py import data/expenses.csv
python main.py summary
python main.py summary --month 2026-11
python main.py list
python main.py add --date 2026-11-21 --category Food --description Tea --amount 40
python main.py delete 21
python main.py export --format csv --out backup.csv
```

The first import of the included sample CSV adds 20 rows. Running the same import again skips the 20 duplicates. Expected original sample total: **₹15,700**.

## Notes
- The SQLite file `expenses.db` is created automatically next to `db.py` and is intentionally excluded from Git.
- Do not commit passwords, access tokens or other credentials.

## Internship
SkillMe Python Internship — Week 3: Save to SQLite and Handle Errors.
