"""SQLite database layer for PyAnalytics Expense Tracker (Week 3)."""
from pathlib import Path
import sqlite3

DB_NAME = str(Path(__file__).resolve().with_name("expenses.db"))


class ExpenseError(Exception):
    """Friendly application error shown to the user."""


def connect_db():
    return sqlite3.connect(DB_NAME)


def create_table():
    try:
        with connect_db() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    amount REAL NOT NULL CHECK(amount >= 0),
                    UNIQUE(date, category, description, amount)
                )
            """)
    except sqlite3.Error as exc:
        raise ExpenseError(f"Database error: {exc}") from exc


def add_expense(date, category, description, amount):
    create_table()
    try:
        with connect_db() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO expenses(date, category, description, amount) VALUES (?, ?, ?, ?)",
                (date, category, description, amount),
            )
            return cur.rowcount == 1
    except sqlite3.Error as exc:
        raise ExpenseError(f"Database error: {exc}") from exc


def get_all(month=None):
    create_table()
    try:
        with connect_db() as conn:
            if month:
                cur = conn.execute(
                    "SELECT id, date, category, description, amount FROM expenses WHERE date LIKE ? ORDER BY date, id",
                    (month + "-%",),
                )
            else:
                cur = conn.execute(
                    "SELECT id, date, category, description, amount FROM expenses ORDER BY date, id"
                )
            return cur.fetchall()
    except sqlite3.Error as exc:
        raise ExpenseError(f"Database error: {exc}") from exc


def totals_by_category(month=None):
    create_table()
    try:
        with connect_db() as conn:
            if month:
                cur = conn.execute(
                    "SELECT category, SUM(amount) FROM expenses WHERE date LIKE ? GROUP BY category ORDER BY category",
                    (month + "-%",),
                )
            else:
                cur = conn.execute(
                    "SELECT category, SUM(amount) FROM expenses GROUP BY category ORDER BY category"
                )
            return cur.fetchall()
    except sqlite3.Error as exc:
        raise ExpenseError(f"Database error: {exc}") from exc


def delete_expense(expense_id):
    create_table()
    try:
        with connect_db() as conn:
            cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            return cur.rowcount == 1
    except sqlite3.Error as exc:
        raise ExpenseError(f"Database error: {exc}") from exc
