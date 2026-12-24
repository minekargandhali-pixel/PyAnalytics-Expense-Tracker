
import pytest
from app import create_app
import web_db


@pytest.fixture
def client(tmp_path):
    test_database = tmp_path / "test_expenses.db"

    test_app = create_app(test_database)
    test_app.config["TESTING"] = True

    with test_app.test_client() as test_client:
        yield test_client


def test_dashboard_shows_totals(client):
    web_db.add_expense(
        "2026-03-01", "Food", "Lunch", 100,
        client.application.config["DB_PATH"]
    )
    web_db.add_expense(
        "2026-03-02", "Travel", "Bus", 50,
        client.application.config["DB_PATH"]
    )

    response = client.get("/")

    assert response.status_code == 200
    assert b"150.00" in response.data
    assert b"Food" in response.data
    assert b"Travel" in response.data


def test_add_form_saves_valid_expense(client):
    response = client.post("/add", data={
        "date": "2026-03-10",
        "category": "Food",
        "description": "Lunch",
        "amount": "150"
    })

    assert response.status_code == 302

    records = web_db.get_all_expenses(
        client.application.config["DB_PATH"]
    )

    assert len(records) == 1
    assert records[0]["description"] == "Lunch"
    assert records[0]["amount"] == 150


def test_add_form_rejects_invalid_amount(client):
    response = client.post("/add", data={
        "date": "2026-03-10",
        "category": "Food",
        "description": "Lunch",
        "amount": "abc"
    })

    assert response.status_code == 400

    records = web_db.get_all_expenses(
        client.application.config["DB_PATH"]
    )

    assert len(records) == 0


def test_month_filter(client):
    path = client.application.config["DB_PATH"]

    web_db.add_expense(
        "2026-03-01", "Food", "March Lunch", 100, path
    )
    web_db.add_expense(
        "2026-04-01", "Travel", "April Bus", 200, path
    )

    response = client.get("/expenses?month=2026-03")

    assert response.status_code == 200
    assert b"March Lunch" in response.data
    assert b"April Bus" not in response.data


def test_invalid_month_is_rejected(client):
    response = client.get("/expenses?month=not-a-month")

    assert response.status_code == 400


def test_csv_import_skips_bad_rows(tmp_path):
    csv_file = tmp_path / "sample.csv"
    test_database = tmp_path / "import_test.db"

    csv_file.write_text(
        "date,category,description,amount\n"
        "2026-03-01,Food,Lunch,100\n"
        "2026-03-02,Travel,Bus,abc\n"
        "2026-03-03,Shopping,Shoes,200\n",
        encoding="utf-8"
    )

    imported, skipped = web_db.import_csv(
        csv_file, test_database
    )

    assert imported == 2
    assert skipped == 1

    records = web_db.get_all_expenses(test_database)

    assert len(records) == 2
