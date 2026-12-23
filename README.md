## Run

### 1. Check available commands
```bash
python main.py --help
```

### 2. Import expenses from CSV
```bash
python main.py import data/expenses.csv
```

### 3. Test duplicate prevention
```bash
python main.py import data/expenses.csv
```

### 4. View expense summary
```bash
python main.py summary
```

### 5. View monthly summary
```bash
python main.py summary --month 2026-11
```

### 6. List all expenses
```bash
python main.py list
```

### 7. Add a new expense
```bash
python main.py add --date 2026-11-21 --category Food --description Tea --amount 40
```

### 8. Export expenses to CSV
```bash
python main.py export expenses_export.csv
```

The first import of the included sample CSV adds 20 records. Running the same import again skips all 20 duplicate records.

**Expected original sample total: ₹15,700.**
