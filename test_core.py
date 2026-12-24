import pytest

import db
from db import ExpenseError
from storage import clean_expense, import_csv


def test_clean_expense_rejects_bad_amount():
    with pytest.raises(ExpenseError):
        clean_expense("2026-11-01", "Food", "Lunch", "abc")
    with pytest.raises(ExpenseError):
        clean_expense("2026-11-01", "Food", "Lunch", "-50")


def test_clean_expense_rejects_bad_date():
    with pytest.raises(ExpenseError):
        clean_expense("01-11-2026", "Food", "Lunch", "100")


def test_clean_expense_normalises_valid_row():
    row = clean_expense(" 2026-11-01 ", " food ", " Lunch ", "250.5")
    assert row == ("2026-11-01", "Food", "Lunch", 250.5)


def test_add_expense_and_duplicate(temp_db):
    assert db.add_expense("2026-11-01", "Food", "Lunch", 250) is True
    assert db.add_expense("2026-11-01", "Food", "Lunch", 250) is False
    assert len(db.get_all()) == 1


def test_totals_by_category(temp_db):
    db.add_expense("2026-11-01", "Food", "Lunch", 100)
    db.add_expense("2026-11-02", "Food", "Dinner", 200)
    db.add_expense("2026-11-03", "Travel", "Bus", 50)
    assert dict(db.totals_by_category()) == {"Food": 300.0, "Travel": 50.0}


def test_month_filter(temp_db):
    db.add_expense("2026-10-30", "Food", "Old", 10)
    db.add_expense("2026-11-01", "Food", "New", 20)
    assert len(db.get_all("2026-11")) == 1
    assert dict(db.totals_by_category("2026-10")) == {"Food": 10.0}
    assert db.get_all("2026-12") == []


def test_import_csv_counts_good_duplicate_and_bad_rows(temp_db, tmp_path):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text(
        "date,category,description,amount\n"
        "2026-11-01,Food,Lunch,100\n"
        "2026-11-01,Food,Lunch,100\n"
        "2026-11-02,Food,Tea,abc\n")
    imported, dupes, invalid = import_csv(str(csv_file))
    assert (imported, dupes, len(invalid)) == (1, 1, 1)


def test_import_missing_file_gives_friendly_error(temp_db):
    with pytest.raises(ExpenseError, match="File not found"):
        import_csv("no_such_file.csv")
