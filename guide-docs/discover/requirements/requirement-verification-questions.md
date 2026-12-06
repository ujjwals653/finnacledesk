# Requirement Verification Questions - Module 3a

These questions help clarify the tool's behavior before implementation.

## Question 1: Error handling for no asker
When the tool is called without an asker_id in the request's _meta, what should happen?

A. Return an empty list
B. Raise a RuntimeError with a message "No asker_id in request"
C. Raise a ValueError with a message about missing asker
D. Log a warning and return empty list
**E. Other (please describe)**

**Recommended:** B — Raise a RuntimeError with a message "No asker_id in request", because the test expects `result.isError` to be true and checks for "asker" in the error message.

[Answer]: Approved (B) B

## Question 2: Unknown employee handling
When the tool is called with an employee_id that doesn't exist in expense_claims.csv (like E999), what should happen?

A. Raise an error "Unknown employee"
B. Return an empty list (no claims found)
C. Return an error message in the JSON
D. Check employees.csv first and raise an error if not found
**E. Other (please describe)**

**Recommended:** B — Return an empty list, because the test `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`.

[Answer]: Approved (B) B

## Question 3: Date field format
The CSV has dates like "2026-12-07". How should they appear in the JSON output?

A. As ISO 8601 strings "2026-12-07T00:00:00Z"
B. As YYYY-MM-DD strings "2026-12-07"
C. As Unix timestamps
D. As relative strings like "2 days ago"
**E. Other (please describe)**

**Recommended:** B — As YYYY-MM-DD strings, matching the CSV format and the success criteria description.

[Answer]: Approved (B) B

## Question 4: Amount field format
The CSV has amounts like "650" and "1840". How should they appear in the JSON output?

A. As integers (650, 1840)
B. As floats with two decimals (650.00, 1840.00)
C. As strings with rupee symbol ("₹650", "₹1840")
D. As strings without symbol ("650", "1840")
**E. Other (please describe)**

**Recommended:** A — As integers or numbers matching the CSV, since the description says "amounts in rupees" but doesn't specify formatting, and CSV parsing will naturally produce numbers.

[Answer]: Approved (A) A

## Question 5: Field selection
The CSV has these columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should all fields be returned?

A. Return all CSV columns
B. Exclude decided_by and submitted_on
C. Return only the fields the test checks
D. Return only fields useful to employees (exclude decided_by)
**E. Other (please describe)**

**Recommended:** A — Return all CSV columns, because the test `test_each_claim_has_the_described_fields` checks for all 8 fields including submitted_on and decided_by might be empty for pending claims.

[Answer]: Approved (A) A

## Assumptions

1. The CSV files are well-formed and don't need validation beyond basic reading
2. The tool reads data/expense_claims.csv on every call (no caching)
3. Claims are sorted by expense_date descending to show newest first (the expense date, so "my last claim" is the first one)
4. Empty string in decided_by (for pending claims) is returned as-is
5. The tool's description in the docstring must list all 8 fields with their formats
