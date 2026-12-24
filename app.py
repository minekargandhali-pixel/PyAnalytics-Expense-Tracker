
from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
import math
import web_db


def create_app(db_path=web_db.DEFAULT_DB):
    app = Flask(__name__)
    app.config["DB_PATH"] = str(db_path)

    web_db.init_db(app.config["DB_PATH"])

    @app.route("/")
    def dashboard():
        path = app.config["DB_PATH"]

        total = web_db.get_total(path)
        categories = web_db.get_category_totals(path)

        return render_template(
            "index.html",
            total=total,
            categories=categories
        )

    @app.route("/expenses")
    def expenses():
        month = request.args.get("month", "").strip()

        if month:
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError:
                return "Invalid month. Use YYYY-MM.", 400

        records = web_db.get_all_expenses(
            app.config["DB_PATH"],
            month or None
        )

        return render_template(
            "expenses.html",
            expenses=records,
            selected_month=month,
            error=None
        )

    @app.route("/add", methods=["POST"])
    def add_expense():
        expense_date = request.form.get("date", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        amount_text = request.form.get("amount", "").strip()

        try:
            amount = float(amount_text)

            if not math.isfinite(amount) or amount <= 0:
                raise ValueError("Amount must be positive.")

            if not expense_date or not category or not description:
                raise ValueError("All fields are required.")

            datetime.strptime(expense_date, "%Y-%m-%d")

            web_db.add_expense(
                expense_date,
                category,
                description,
                amount,
                app.config["DB_PATH"]
            )

        except (ValueError, TypeError):
            records = web_db.get_all_expenses(app.config["DB_PATH"])

            return render_template(
                "expenses.html",
                expenses=records,
                selected_month="",
                error="Invalid details. Enter a valid date and a positive amount."
            ), 400

        return redirect(url_for("expenses"))

    return app


# This variable is required for normal Flask use and imports such as:
# from app import app
app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
