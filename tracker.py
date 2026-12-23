"""Expense model and database-backed tracker."""
import db


class Expense:
    def __init__(self, date, category, description, amount, expense_id=None):
        self.id = expense_id
        self.date = date
        self.category = category
        self.description = description
        self.amount = float(amount)

    def __str__(self):
        return (f"{self.id!s:<4} {self.date:<12} {self.category:<15} "
                f"{self.description:<20} ₹{self.amount:,.2f}")


class ExpenseTracker:
    def add_expense(self, expense):
        return db.add_expense(expense.date, expense.category,
                              expense.description, expense.amount)

    def load(self, month=None):
        return [Expense(date, category, desc, amount, expense_id)
                for expense_id, date, category, desc, amount in db.get_all(month)]

    def total_spent(self, month=None):
        return sum(expense.amount for expense in self.load(month))

    def totals_by_category(self, month=None):
        return dict(db.totals_by_category(month))

    def biggest_expense(self, month=None):
        expenses = self.load(month)
        return max(expenses, key=lambda expense: expense.amount) if expenses else None

    def search_expenses(self, keyword, month=None):
        keyword = keyword.strip().lower()
        return [expense for expense in self.load(month)
                if keyword in expense.description.lower()]
