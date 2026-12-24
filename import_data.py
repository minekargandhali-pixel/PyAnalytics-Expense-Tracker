
import sys
import web_db


def main():
    if len(sys.argv) != 2:
        print("Usage: python import_data.py data/expenses.csv")
        return

    try:
        imported, skipped = web_db.import_csv(sys.argv[1])

        print("CSV import completed.")
        print("Imported rows:", imported)
        print("Skipped rows:", skipped)

    except (OSError, ValueError) as error:
        print("Import failed:", error)


if __name__ == "__main__":
    main()
