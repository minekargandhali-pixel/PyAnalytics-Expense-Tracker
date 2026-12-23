"""CSV import and export utilities."""
import csv
from datetime import datetime

from db import ExpenseError, add_expense, get_all

REQUIRED_COLUMNS = {"date", "category", "description", "amount"}


def clean_expense(date, category, description, amount):
    date = str(date).strip()
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError as exc:
        raise ExpenseError(f"invalid date '{date}' (use YYYY-MM-DD)") from exc

    category = str(category).strip().title()
    description = str(description).strip()
    if not category or not description:
        raise ExpenseError("category and description cannot be empty")

    try:
        amount = float(str(amount).strip().replace("₹", "").replace(",", ""))
    except ValueError as exc:
        raise ExpenseError(f"invalid amount '{amount}'") from exc
    if amount < 0:
        raise ExpenseError("amount cannot be negative")
    return date, category, description, amount


def import_csv(path):
    imported = duplicates = 0
    invalid = []
    try:
        with open(path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            columns = {str(c).strip().lower() for c in (reader.fieldnames or [])}
            missing = REQUIRED_COLUMNS - columns
            if missing:
                raise ExpenseError("CSV is missing column(s): " + ", ".join(sorted(missing)))
            for line_no, raw in enumerate(reader, start=2):
                row = {(k or "").strip().lower(): v for k, v in raw.items()}
                try:
                    record = clean_expense(row.get("date"), row.get("category"),
                                           row.get("description"), row.get("amount"))
                    if add_expense(*record):
                        imported += 1
                    else:
                        duplicates += 1
                except (ExpenseError, TypeError, AttributeError) as exc:
                    invalid.append((line_no, str(exc)))
    except FileNotFoundError as exc:
        raise ExpenseError(f"File not found: {path}") from exc
    except PermissionError as exc:
        raise ExpenseError(f"Permission denied: {path}") from exc
    except UnicodeDecodeError as exc:
        raise ExpenseError("Could not read the file. Is it a valid CSV?") from exc
    except IsADirectoryError as exc:
        raise ExpenseError(f"That is a folder, not a CSV file: {path}") from exc
    return imported, duplicates, invalid


def export_csv(path):
    rows = get_all()
    try:
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["date", "category", "description", "amount"])
            for _id, date, category, description, amount in rows:
                writer.writerow([date, category, description, amount])
    except OSError as exc:
        raise ExpenseError(f"Could not write {path}: {exc}") from exc
    return len(rows)
