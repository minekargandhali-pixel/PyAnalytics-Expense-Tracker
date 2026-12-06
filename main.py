
import csv
import os


# 1. Load expenses from CSV file
def load_expenses(path):
    expenses = []

    try:
        with open(path, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            required_columns = {
                "date", "category", "description", "amount"
            }

            if not required_columns.issubset(reader.fieldnames or []):
                print("Error: CSV columns are missing.")
                return []

            for row in reader:
                try:
                    row["amount"] = float(row["amount"])
                    expenses.append(row)
                except (ValueError, TypeError):
                    print("Invalid record skipped:", row)

    except FileNotFoundError:
        print("Error: CSV file not found.")

    except PermissionError:
        print("Error: Permission denied.")

    except OSError as error:
        print("File error:", error)

    return expenses


# 2. Calculate total expenses
def total_spent(expenses):
    total = 0

    for expense in expenses:
        total += expense["amount"]

    return total


# 3. Calculate category-wise totals
def totals_by_category(expenses):
    totals = {}

    for expense in expenses:
        category = expense["category"]
        amount = expense["amount"]

        totals[category] = totals.get(category, 0) + amount

    return totals


# 4. Find the biggest expense
def biggest_expense(expenses):
    if not expenses:
        return None

    return max(expenses, key=lambda x: x["amount"])


# 5. Display all expenses
def show_all_expenses(expenses):
    if not expenses:
        print("No expenses available.")
        return

    print("\nALL EXPENSE RECORDS")
    print("-" * 65)

    print(
        f"{'Date':<14}"
        f"{'Category':<16}"
        f"{'Description':<22}"
        f"{'Amount':>10}"
    )

    print("-" * 65)

    for expense in expenses:
        print(
            f"{expense['date']:<14}"
            f"{expense['category']:<16}"
            f"{expense['description']:<22}"
            f"{expense['amount']:>10.2f}"
        )

    print("-" * 65)
    print(f"Total Spent: Rs. {total_spent(expenses):.2f}")


# 6. Display category totals
def show_category_totals(expenses):
    if not expenses:
        print("No expenses available.")
        return

    totals = totals_by_category(expenses)

    print("\nCATEGORY-WISE TOTALS")
    print("-" * 40)

    print(f"{'Category':<20}{'Amount':>15}")
    print("-" * 40)

    for category, amount in sorted(totals.items()):
        print(f"{category:<20}{amount:>15.2f}")

    print("-" * 40)
    print(f"{'Overall Total':<20}{total_spent(expenses):>15.2f}")


# 7. Display biggest expense
def show_biggest_expense(expenses):
    biggest = biggest_expense(expenses)

    if biggest is None:
        print("No expenses available.")
        return

    print("\nBIGGEST EXPENSE")
    print("-" * 40)

    print("Date        :", biggest["date"])
    print("Category    :", biggest["category"])
    print("Description :", biggest["description"])
    print("Amount      : Rs.", f"{biggest['amount']:.2f}")


# 8. Main menu
def main():
    file_path = os.path.join("data", "expenses.csv")

    expenses = load_expenses(file_path)

    if not expenses:
        print("No valid expense data loaded.")
        return

    while True:
        print("\n========================================")
        print("       PyAnalytics - EXPENSE TRACKER")
        print("========================================")

        print("1. Show All Expenses")
        print("2. Totals By Category")
        print("3. Biggest Expense")
        print("4. Quit")

        print("========================================")

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            show_all_expenses(expenses)

        elif choice == "2":
            show_category_totals(expenses)

        elif choice == "3":
            show_biggest_expense(expenses)

        elif choice == "4":
            print("\nThank you for using PyAnalytics!")
            print("Program closed successfully.")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()
