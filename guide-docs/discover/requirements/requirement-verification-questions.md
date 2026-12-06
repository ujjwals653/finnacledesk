# Requirement Verification Questions: Module 4

## Question 1: Edge case for expense_date parsing
When comparing dates, should we handle claims where `expense_date` might arrive as a string "YYYY-MM-DD" or always expect a `date` object?

A. Always parse from string "YYYY-MM-DD" format
B. Always expect a `date` object already parsed
C. Handle both string and date object flexibly
D. Other (please describe)

**Recommended:** A — the tests show strings like "2026-12-07", and comparing dates means parsing them first.

**Reason:** The docstring says "expense_date (YYYY-MM-DD)" and the tests pass strings. We should parse once at the start of the function.

[Answer]: A (using recommended) A


## Question 2: Handling malformed or missing dates
If `expense_date` is missing, empty, or can't be parsed as a valid date, what should happen?

A. Return "refused" with decided_by "FIN-003"
B. Return "manager_review" with decided_by ""
C. Raise an exception (let the caller handle it)
D. Other (please describe)

**Recommended:** B — anything not clearly fine goes to manager review, not approval or refusal.

**Reason:** A malformed date means we can't verify the claim's validity, so a person should look at it.

[Answer]: B (using recommended) B


## Question 3: Vendor normalization details
For duplicate detection, "ignore capitals and extra spaces" means normalizing vendors. Should we also strip leading/trailing spaces?

A. Strip leading/trailing spaces, collapse internal spaces, lowercase
B. Only collapse internal spaces and lowercase (keep leading/trailing)
C. Only lowercase (keep all spaces as-is)
D. Other (please describe)

**Recommended:** A — "CAFE  AROMA" and "Cafe  Aroma " should both become "cafe aroma".

**Reason:** The test shows "Cafe  Aroma " (with trailing space) matching "CAFE AROMA", so full normalization makes sense.

[Answer]: A (using recommended) A


## Question 4: Check ordering and descriptions
The function returns a list of checks with "checked" descriptions. Should these be:

A. Technical descriptions for debugging (e.g., "claim.amount=2501, limit=2500")
B. Plain English for a business user (e.g., "₹2,501 against limit of ₹2,500")
C. Simple factual statements (e.g., "Amount: 2501, Grade 3 limit: 2500")
D. Other (please describe)

**Recommended:** C — factual and clear, without formatting symbols or jargon.

**Reason:** The checks go into an audit trail. They should be readable and testable without depending on currency formatting.

[Answer]: C (using recommended) C


## Question 5: Multiple rule failures
If a claim fails both the meal limit (FIN-001) and the deadline (FIN-003), which takes precedence?

A. First failure in order: FIN-001 determines the decision
B. Last failure in order: FIN-003 determines the decision
C. Duplicates (FIN-008) always win, then deadline (FIN-003), then anything else goes to manager_review
D. Other (please describe)

**Recommended:** C — the test "a duplicate wins over the deadline" and the docstring's refusal rules suggest this priority.

**Reason:** The docstring says "refused" only for FIN-008 or FIN-003. Over-limit goes to manager_review. So: duplicate beats deadline; deadline stands if no duplicate; anything else is manager_review.

[Answer]: C (using recommended) C


## Question 6: Unknown grade behavior
If the grade is an empty string "" or not in the meal_limit dictionary, the claim goes to manager_review. Should the FIN-001 check still appear in the checks list?

A. Yes, with passed=False and a note like "No limit known for grade ''"
B. Yes, with passed=True (since we can't say it failed)
C. Skip the FIN-001 check entirely when grade is unknown
D. Other (please describe)

**Recommended:** A — all three checks should always appear, showing what was compared and whether it passed.

**Reason:** The test expects three checks in the list: ["FIN-001", "FIN-003", "FIN-008"]. An unknown grade means FIN-001 fails.

[Answer]: A (using recommended) A


---

## Assumptions

1. **Pure function:** `decide_claim()` has no side effects. It reads only its arguments and returns only its result.

2. **Date objects internally:** Even if dates arrive as strings, we convert them to `datetime.date` for comparison to avoid text-based errors (e.g., "2026-11-9" vs "2026-11-09").

3. **Empty earlier_claims is valid:** An employee's first claim has `earlier_claims=[]`, which means no duplicates exist.

4. **Vendor is always a string:** Even if empty or unusual, we can normalize it. An empty vendor "" is a valid (if odd) vendor name.

5. **Amount is always numeric:** The caller ensures `amount` is a float or int, never a string like "1200.00".

6. **All three checks always returned:** The checks list always has three entries, one per rule, in order: FIN-001, FIN-003, FIN-008.
