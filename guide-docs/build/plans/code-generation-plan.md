# Code Generation Plan: Module 4

## Steps

### Setup and helpers

- [x] **Step 1:** Import `datetime` for date parsing and comparison.

- [x] **Step 2:** Write a helper function `normalize_vendor(vendor: str) -> str` that strips leading/trailing whitespace, collapses multiple spaces to single spaces, and converts to lowercase. This keeps the duplicate-detection logic clean.

### Parse and validate inputs

- [x] **Step 3:** Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date`. Wrap in try/except to catch `ValueError` for malformed dates. If parsing fails, set a flag to mark FIN-003 as failed with a note about invalid date.

- [x] **Step 4:** Calculate claim age in days: `(today - expense_date).days`. Store this for the FIN-003 check.

### Build duplicate lookup set

- [x] **Step 5:** Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`. Iterate through `earlier_claims`, normalize each vendor with the helper function, and add `(normalized_vendor, claim["expense_date"])` to the set. This one-time build makes each duplicate check O(1).

### Check FIN-001: Meal limit by grade

- [x] **Step 6:** Look up `claim["grade"]` in `rules["meal_limit"]`. If the grade exists, check if `claim["amount"] <= limit`. If the grade doesn't exist or is empty, the check fails.

- [x] **Step 7:** Create the FIN-001 check dictionary with:
  - `rule_id`: "FIN-001"
  - `name`: "Meal limit for grade"
  - `checked`: A string like "Amount: 2500, Grade 3 limit: 2500" or "Amount: 1200, No limit known for grade ''"
  - `passed`: True if the amount is at or under the limit, False otherwise

### Check FIN-003: Deadline (30 days)

- [x] **Step 8:** Compare the claim age (from Step 4) against `rules["max_age_days"]`. The check passes if `age <= max_age_days`. If the date was malformed (flag from Step 3), the check fails.

- [x] **Step 9:** Create the FIN-003 check dictionary with:
  - `rule_id`: "FIN-003"
  - `name`: "Claim submitted within deadline"
  - `checked`: A string like "Expense date: 2026-11-09, Age: 30 days, Deadline: 30 days" or "Invalid expense date format"
  - `passed`: True if age <= max_age_days, False otherwise

### Check FIN-008: Duplicate detection

- [x] **Step 10:** Normalize the current claim's vendor and create the pair `(normalized_vendor, claim["expense_date"])`. Check if this pair exists in the set from Step 5. If it does, the claim is a duplicate and the check fails.

- [x] **Step 11:** Create the FIN-008 check dictionary with:
  - `rule_id`: "FIN-008"
  - `name`: "No duplicate claim"
  - `checked`: A string like "Vendor: Cafe Aroma, Date: 2026-12-07, Found in earlier claims: Yes" or "...Found in earlier claims: No"
  - `passed`: True if not a duplicate, False if duplicate

### Determine decision and decided_by

- [x] **Step 12:** Implement the decision logic with priority:
  - If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 failed (late or bad date): `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if FIN-001 failed (over limit or no limit): `decision = "manager_review"`, `decided_by = ""`
  - Else all three passed: `decision = "approved"`, `decided_by = "AUTO-001"`

### Return the result

- [x] **Step 13:** Return a dictionary with three keys: `"decision"`, `"decided_by"`, and `"checks"` (the list of three check dictionaries in order: FIN-001, FIN-003, FIN-008).

### Remove the NotImplementedError

- [x] **Step 14:** Delete the line `raise NotImplementedError("Module 4: fill in decide_claim()")` from the function.

## Verification after coding

After all steps are complete:

- [x] **Step 15:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] **Step 16:** Run `uv run pytest` to ensure no regression in earlier modules' tests.

- [x] **Step 17:** Run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and verify the response includes "Approved automatically (AUTO-001)".

- [x] **Step 18:** Run `uv run check.py` and verify every line passes (no linting or type errors).
