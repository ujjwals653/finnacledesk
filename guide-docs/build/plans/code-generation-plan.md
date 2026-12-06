# Code Generation Plan - Module 3a: Expense Claims Tool

## Steps

### 1. Add empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput` class that inherits from `BaseModel`
- [x] Leave the class body empty (using `pass`) so it accepts no fields
- [x] Place it after the `SearchHandbookInput` class in `finnacle_mcp_server/server.py`

### 2. Add the tool function with decorator and signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: no input parameters beyond `ctx` because the tool takes no inputs

### 3. Write the tool's docstring
- [x] Describe what the tool does: "Get the expense claims of the employee who is asking"
- [x] State that it takes no input
- [x] List what it returns: "a JSON list of expense claims, newest first by expense_date"
- [x] Document all 8 fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees as integer), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State that empty list is returned if the employee has no claims

### 4. Read and validate the asker
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check `if asker_id is None:` and raise `RuntimeError("No asker_id in request")`
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

### 5. Read and parse the expense claims CSV
- [x] Open `data/expense_claims.csv` using `csv.DictReader`
- [x] Read all rows into a list of dictionaries
- [x] Handle the file with a context manager (`with open(...)`)

### 6. Filter claims for the asker
- [x] Filter the list to include only claims where `row["employee_id"] == asker_id`
- [x] Store the filtered claims in a list

### 7. Convert amount field to integer
- [x] For each claim in the filtered list, convert `claim["amount"]` from string to int
- [x] Keep all other fields as strings from the CSV

### 8. Sort claims by expense_date descending
- [x] Sort the filtered list using `sorted()` with `key=lambda c: c["expense_date"]`
- [x] Use `reverse=True` to get newest (latest date) first

### 9. Return the claims as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to convert the list to JSON
- [x] Return the JSON string

### 10. Run tests and save outputs to files
- [x] Run `uv run pytest tests/test_module3a.py > test_output.txt 2>&1`
- [x] Run `uv run tools_check.py --as E017 > tools_e017.txt 2>&1`
- [x] Run `uv run tools_check.py --as E012 > tools_e012.txt 2>&1`
- [x] Run `uv run check.py > check_output.txt 2>&1`
- [x] Read each output file to verify success

### 11. Clean up temporary files
- [x] Delete `test_output.txt`
- [x] Delete `tools_e017.txt`
- [x] Delete `tools_e012.txt`
- [x] Delete `check_output.txt`
- [x] Delete any extra test files created

## Technical notes

**Why no Pydantic validation for the tool's input:** The tool intentionally accepts no parameters, so there's nothing to validate. The empty `GetMyExpenseClaimsInput` model enforces this at the schema level.

**Why sorting by string works:** Dates in YYYY-MM-DD format sort correctly as strings because the most significant part (year) comes first. "2026-12-02" > "2026-11-20" alphabetically.

**Why convert amount to int:** The CSV contains numeric strings like "650". Converting to int makes the JSON output cleaner and matches the requirement that amounts are in rupees (integers).

**CSV module:** Python's `csv.DictReader` automatically reads the first row as headers and returns each data row as a dictionary with header names as keys.
