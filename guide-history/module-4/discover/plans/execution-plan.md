# Execution Plan: Module 4

## Files to change

**1. `claim_rules.py`** — Fill in the `decide_claim()` function body (currently raises NotImplementedError).

This is the only application code change. The given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`) and the locked test file (`tests/test_module4.py`) remain unchanged.

## Implementation order

**Step 1:** Parse the expense_date string into a `datetime.date` object. Handle malformed dates by catching exceptions and treating them as a failed check.

**Step 2:** Build a set of normalized (vendor, date) pairs from `earlier_claims` for fast duplicate lookup. Normalize vendors by stripping whitespace, collapsing internal spaces to single spaces, and converting to lowercase.

**Step 3:** Check FIN-001 (meal limit): Look up the grade in `rules["meal_limit"]`. If found, compare amount <= limit. Record the check with what was compared and whether it passed.

**Step 4:** Check FIN-003 (deadline): Calculate the age in days by subtracting expense_date from today. Compare against `rules["max_age_days"]`. Record the check.

**Step 5:** Check FIN-008 (duplicate): Normalize the current claim's vendor and check if the (normalized_vendor, expense_date) pair is in the set from Step 2. Record the check.

**Step 6:** Determine the decision and decided_by based on which checks passed:
- If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
- Else if FIN-003 failed (late): decision="refused", decided_by="FIN-003"
- Else if FIN-001 failed (over limit or unknown grade): decision="manager_review", decided_by=""
- Else all passed: decision="approved", decided_by="AUTO-001"

**Step 7:** Return the dictionary with decision, decided_by, and the list of three checks.

## Tests to write

No new test files needed. The locked tests in `tests/test_module4.py` cover all requirements. I will run:
- `uv run pytest tests/test_module4.py` to verify the implementation
- `uv run pytest` to ensure no regression in earlier modules
- `uv run check.py` for code quality

## What will not be done

- No changes to `claim_decision.py` or any other given files
- No changes to `tests/test_module4.py` (locked)
- No new validation beyond the three rules (the caller in `claim_decision.py` already handles AUTO-001 guardrails like checking for order-giving text in receipts)
- No database schema changes or new data files
