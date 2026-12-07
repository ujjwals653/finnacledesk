# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py`: a pure Python function that applies three business rules to decide whether an expense claim should be approved, refused, or sent to a manager for review. The function takes all its data as arguments (no AI calls, no file reading, no database queries, no system clock) so it's testable and cannot be manipulated by prompt injection in a receipt.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)

The claim's amount must be at or below the meal limit for the employee's grade. The limits come from `rules["meal_limit"]`, a dictionary like `{"1": 1500.0, "2": 2000.0, "3": 2500.0}`. A claim for 2500 rupees from a grade-3 employee passes; 2501 rupees fails. If the employee's grade is not in the dictionary (including an empty string ""), the check fails because we don't know what limit applies.

**Test:** Call with amount=2500, grade="3": passes. Call with amount=2501, grade="3": fails and returns manager_review. Call with grade="": fails and returns manager_review.

### FR2: Check the 30-day deadline (FIN-003)

The claim's expense date must be at most `rules["max_age_days"]` calendar days old, counting from `today` (the course's business date, passed as a `datetime.date`). A claim 30 days old passes; 31 days old is refused with decided_by "FIN-003". The function parses `expense_date` from the string format "YYYY-MM-DD" into a `datetime.date` for comparison. If the date string is malformed or missing, the check fails and the claim goes to manager_review.

**Test:** With today=2026-12-09 and max_age_days=30, expense_date="2026-11-09" (exactly 30 days) passes. "2026-11-08" (31 days) is refused by FIN-003. An invalid date like "not-a-date" goes to manager_review.

### FR3: Detect duplicate claims (FIN-008)

A claim is a duplicate if `earlier_claims` (this employee's claims already on file) contains a claim with the same vendor and expense date. Vendor matching ignores capitals and extra spaces: "CAFE  AROMA", "Cafe Aroma", and "cafe aroma" are all the same. The function builds a set of normalized (vendor, date) pairs once from `earlier_claims`, then checks the current claim's pair with a single lookup. A duplicate is refused with decided_by "FIN-008".

**Test:** earlier_claims=[{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}], current claim vendor="Cafe  Aroma ", expense_date="2026-12-07": refused by FIN-008. Same vendor, different date: not a duplicate, check passes.

### FR4: Return decision, decided_by, and checks

The function returns a dictionary with three keys:
- `"decision"`: "approved", "refused", or "manager_review"
- `"decided_by"`: "AUTO-001" if approved, "FIN-008" or "FIN-003" if refused, "" for manager_review
- `"checks"`: a list of three dictionaries, one per rule in order (FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (a plain-English description of what was compared), and `passed` (True/False)

**Test:** Every call returns all three checks in the list. The `checked` field for FIN-001 might say "Amount: 2500, Grade 3 limit: 2500". The test suite checks that `checked` is a non-empty string and `passed` is a boolean.

### FR5: Decision priority

The rules are checked in order, but refusal priority is: duplicates (FIN-008) beat the deadline (FIN-003), which beats anything else. If a claim is both a duplicate and past the deadline, it's refused by FIN-008. If it's past the deadline but not a duplicate, it's refused by FIN-003. If it fails only the meal limit (or the grade is unknown), it goes to manager_review with decided_by "". Approval happens only if all three checks pass.

**Test:** A claim that is a duplicate and 60 days old is refused by FIN-008 (duplicate wins). A claim that is not a duplicate but 31 days old is refused by FIN-003. A claim that passes FIN-003 and FIN-008 but fails FIN-001 goes to manager_review.

## Guardrails

**G1: No external state.** The function reads only its four arguments. It calls no AI, opens no files, queries no database, checks no clock. This makes it impossible for a prompt-injection attack on a receipt to change the decision logic.

**G2: Conservative on approval.** Only claims that pass all three checks cleanly are approved. Anything unclear—unknown grade, malformed date, missing rule—goes to manager_review, never to approval. A person reviews the edge cases.

**G3: Refusal authority.** Only two rules can refuse a claim: FIN-008 (duplicate) and FIN-003 (deadline). These are facts. The meal limit (FIN-001) is a policy, so exceeding it goes to a manager, not outright refusal.

**Code enforcement:**
- G1: The function signature takes only `claim, rules, earlier_claims, today`. No `import` of file, database, or HTTP libraries. The tests run with no environment setup.
- G2: The decision logic checks `if grade not in rules["meal_limit"]` → manager_review. Any exception during date parsing → manager_review (via try/except).
- G3: The only paths to `decision="refused"` are `if is_duplicate` → "FIN-008" and `elif age > max_age_days` → "FIN-003".

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py` (locked, 11 tests):** Each test calls `decide_claim()` with specific inputs and asserts the decision, decided_by, and checks. These tests cover passing claims, each rule's pass/fail boundary, unknown grades, duplicates vs. non-duplicates, and decision priority.

2. **Full test suite with `uv run pytest`:** All earlier modules' tests still pass, confirming no regression.

3. **End-to-end test via `ask.py`:** File a receipt (RC-14.png) as employee E012, confirm it, and check the response says "Approved automatically (AUTO-001)". This confirms the function integrates correctly with `claim_decision.py` and the rest of the desk.

4. **Code quality with `uv run check.py`:** The linter passes on `claim_rules.py`, confirming style and type hints are correct.
