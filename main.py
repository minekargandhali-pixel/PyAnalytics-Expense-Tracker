"""PyAnalytics Expense Tracker. Run `python main.py --help` for commands."""
import argparse
import re
import sys
from datetime import datetime

from db import ExpenseError, delete_expense
from storage import clean_expense, export_csv, import_csv
from tracker import Expense, ExpenseTracker


def month_type(value):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value):
        raise argparse.ArgumentTypeError("use YYYY-MM, e.g. 2026-11")
    return value


def build_parser():
    parser = argparse.ArgumentParser(
        prog="main.py", description="PyAnalytics - Expense Tracker (SQLite)")
    sub = parser.add_subparsers(dest="command", required=True)

    command = sub.add_parser("import", help="import expenses from a CSV file")
    command.add_argument("path")

    command = sub.add_parser("add", help="add one expense")
    command.add_argument("--date", default=datetime.today().strftime("%Y-%m-%d"))
    command.add_argument("--category", required=True)
    command.add_argument("--description", required=True)
    command.add_argument("--amount", required=True)

    command = sub.add_parser("summary", help="totals by category")
    command.add_argument("--month", type=month_type)

    command = sub.add_parser("list", help="list all expenses")
    command.add_argument("--month", type=month_type)

    command = sub.add_parser("delete", help="delete an expense by id")
    command.add_argument("id", type=int)

    command = sub.add_parser("export", help="export the database to CSV")
    command.add_argument("--format", choices=["csv"], default="csv")
    command.add_argument("--out", default="export.csv")
    return parser


def show_summary(tracker, month):
    totals = tracker.totals_by_category(month)
    if not totals:
        print("No expenses found" + (f" for {month}." if month else "."))
        return
    print("\nCATEGORY-WISE TOTALS" + (f" ({month})" if month else ""))
    print("-" * 40)
    print(f"{'Category':<20}{'Amount':>15}")
    print("-" * 40)
    for category, amount in totals.items():
        print(f"{category:<20}{amount:>15,.2f}")
    print("-" * 40)
    print(f"{'Overall Total':<20}{tracker.total_spent(month):>15,.2f}")
    biggest = tracker.biggest_expense(month)
    print(f"\nBiggest expense: {biggest.description} ({biggest.category}) "
          f"- ₹{biggest.amount:,.2f} on {biggest.date}")


def run(args):
    tracker = ExpenseTracker()
    if args.command == "import":
        imported, duplicates, invalid = import_csv(args.path)
        print(f"Imported: {imported} | Duplicates skipped: {duplicates} | Invalid rows: {len(invalid)}")
        for line, reason in invalid:
            print(f"  line {line}: {reason}")
    elif args.command == "add":
        record = clean_expense(args.date, args.category, args.description, args.amount)
        added = tracker.add_expense(Expense(*record))
        print("Expense added." if added else "Duplicate - already exists.")
    elif args.command == "summary":
        show_summary(tracker, args.month)
    elif args.command == "list":
        expenses = tracker.load(args.month)
        if not expenses:
            print("No expenses found.")
        for expense in expenses:
            print(expense)
    elif args.command == "delete":
        print("Deleted." if delete_expense(args.id) else f"No expense with id {args.id}.")
    elif args.command == "export":
        print(f"Exported {export_csv(args.out)} row(s) to {args.out}")


def main():
    args = build_parser().parse_args()
    try:
        run(args)
    except ExpenseError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
