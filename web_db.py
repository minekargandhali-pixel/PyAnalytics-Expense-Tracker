
import csv
import math
import sqlite3
from contextlib import contextmanager
from datetime import date


DEFAULT_DB = "web_expenses.db"


@contextmanager
def connection(db_path=DEFAULT_DB):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path=DEFAULT_DB):
    with connection(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0)
            )
        """)


def add_expense(expense_date, category, description, amount,
                db_path=DEFAULT_DB):

    amount = float(amount)

    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("Amount must be a positive number.")

    date.fromisoformat(expense_date)

    category = category.strip().title()
    description = description.strip()

    if not category or not description:
        raise ValueError("Category and description are required.")

    init_db(db_path)

    with connection(db_path) as conn:
        conn.execute("""
            INSERT INTO expenses (date, category, description, amount)
            VALUES (?, ?, ?, ?)
        """, (expense_date, category, description, amount))


def get_all_expenses(db_path=DEFAULT_DB, month=None):
    init_db(db_path)

    with connection(db_path) as conn:
        if month:
            rows = conn.execute("""
                SELECT * FROM expenses
                WHERE substr(date, 1, 7) = ?
                ORDER BY date DESC, id DESC
            """, (month,)).fetchall()
        else:
            rows = conn.execute("""
                SELECT * FROM expenses
                ORDER BY date DESC, id DESC
            """).fetchall()

    return [dict(row) for row in rows]


def get_total(db_path=DEFAULT_DB):
    init_db(db_path)

    with connection(db_path) as conn:
        result = conn.execute("""
            SELECT COALESCE(SUM(amount), 0) AS total
            FROM expenses
        """).fetchone()

    return result["total"]


def get_category_totals(db_path=DEFAULT_DB):
    init_db(db_path)

    with connection(db_path) as conn:
        rows = conn.execute("""
            SELECT category, SUM(amount) AS total
            FROM expenses
            GROUP BY category
            ORDER BY category
        """).fetchall()

    return [dict(row) for row in rows]


def import_csv(csv_path, db_path=DEFAULT_DB):
    init_db(db_path)

    imported = 0
    skipped = 0

    with open(csv_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        required = {"date", "category", "description", "amount"}

        if not reader.fieldnames or not required.issubset(
            set(reader.fieldnames)
        ):
            raise ValueError("CSV must contain date, category, description and amount columns.")

        for row in reader:
            try:
                add_expense(
                    row["date"].strip(),
                    row["category"],
                    row["description"],
                    float(row["amount"]),
                    db_path
                )
                imported += 1
            except (ValueError, TypeError, KeyError):
                skipped += 1

    return imported, skipped
