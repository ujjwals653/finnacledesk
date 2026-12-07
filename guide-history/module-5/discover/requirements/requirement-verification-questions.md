# Requirement Verification Questions: Module 5

## Question 1: Token expiry boundary
When checking if a token is expired, should a token whose expiry time exactly equals the current time be considered expired or still valid?

**A.** Expired (treat `now >= expiry` as expired) — **Recommended**  
**B.** Still valid (treat only `now > expiry` as expired)  
**C.** Other (please describe)

**Why A:** Standard practice treats the boundary as expired: once you reach the expiry timestamp, the token is no longer valid. The test file shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, confirming this choice.

[Answer]: A

---

## Question 2: Invalid token return values
When `check_token()` determines a token is invalid (wrong form or bad signature), should it return empty strings for both claim_id and decision?

**A.** Return `("invalid", "", "")` — **Recommended**  
**B.** Return `("invalid", <parsed_claim_id>, <parsed_decision>)` even if the signature is bad  
**C.** Other (please describe)

**Why A:** The docstring says "For 'invalid', return '' for claim_id and decision." Returning parsed values from an unverified token could encourage unsafe usage.

[Answer]: A

---

## Question 3: Claim ID pattern validation
Should `check_token()` validate that the claim_id part matches the pattern `EXP-\d+` (like `EXP-0035`)?

**A.** Yes, enforce the pattern — **Recommended**  
**B.** No, accept any string in that position  
**C.** Other (please describe)

**Why A:** The docstring says "claim IDs look like EXP-0035" and the TOKEN_PATTERN in approvals.py enforces this with `(EXP-\d+)`. The tests use this form exclusively.

[Answer]: A

---

## Question 4: Race condition handling in record_decision
The WHERE clause for the UPDATE statement should include `status = 'manager_review'` to implement "first click wins". Should the function also check for the existence of the claim_id?

**A.** Use `WHERE claim_id = ? AND status = 'manager_review'` only — **Recommended**  
**B.** Add an existence check with a separate SELECT first  
**C.** Other (please describe)

**Why A:** The module's rules say "Don't read the status first and then write: two clicks at the same moment could both pass the read." One guarded UPDATE is sufficient; a missing claim_id will simply match zero rows.

[Answer]: A

---

## Assumptions

Based on the given files and tests, I am assuming:

1. **The signature payload format is exactly:** `"{claim_id}.{decision}.{expires_at}"` with dots joining the three parts, encoded as UTF-8 bytes for the HMAC.

2. **Valid decision values are:** `"approve"` and `"reject"` only (as shown in approvals.py's DECISIONS dictionary and the TOKEN_PATTERN).

3. **The expiry timestamp is an integer:** represented as a string of 1-12 digits in the token (the TOKEN_PATTERN shows `\d{1,12}`).

4. **The signature is exactly 64 hexadecimal characters:** all lowercase (the test checks `all(c in "0123456789abcdef" for c in sign("a", KEY))`).

5. **The decided_by value for manager decisions is:** the string `"manager"` (as seen in approvals.py's decide() function).

6. **record_decision() does not validate the new_status parameter:** it trusts that approvals.py provides either `"approved"` or `"rejected"` (the values from DECISIONS).

Please fill in your `[Answer]:` for each question, or type "continue" if the recommended options and assumptions are all correct.
