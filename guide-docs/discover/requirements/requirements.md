# Requirements: Module 5 — Signed Links and First-Click-Wins

## Goal
Implement four functions in `links.py` that enable the manager to approve or reject expense claims through secure, time-limited links. Each link carries an HMAC-SHA256 signature that prevents forgery, and the first decision on a claim is permanent, even if the manager clicks twice.

## Functional Requirements

### FR1: Create a cryptographic signature
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the secret key, returned as 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected HMAC output, that different payloads or keys produce different signatures, and that all characters are valid hex.

### FR2: Build a signed token
`make_token(claim_id, decision, expires_at, key)` combines the claim ID, decision (approve or reject), expiry timestamp (seconds since 1970 UTC), and a signature of those three parts into one token: `claim_id.decision.expires_at.signature`.

**How tested:** `test_a_good_link_works()` creates a token and checks its structure (four dot-separated parts starting with the claim ID).

### FR3: Verify a token
`check_token(token, key, now)` validates the token's form, signature, and expiry. It returns a tuple `(outcome, claim_id, decision)` where outcome is `"ok"`, `"invalid"`, or `"expired"`. Invalid means wrong format (claim IDs match `EXP-\d+`, decision is approve or reject, expiry is digits, signature is 64 hex characters) or a signature mismatch. Expired means the current time is at or after the expiry. For invalid tokens, claim_id and decision are empty strings.

**How tested:** `test_a_good_link_works()` checks a valid token returns "ok". `test_a_changed_letter_is_refused()` changes one character in various parts and expects "invalid". `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` test other invalid cases. `test_an_expired_link_is_refused()` checks expiry at and after the boundary.

### FR4: Record the manager's decision exactly once
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to `"manager"`, but only if the claim's current status is `"manager_review"`. It returns `True` if the update changed a row (this click was first) and `False` if zero rows changed (someone already decided). The function does not commit; the caller manages the transaction.

**How tested:** `test_the_first_click_records_the_decision()` verifies the first call returns True and updates the database. `test_a_second_click_changes_nothing()` calls it twice with different decisions and checks the second returns False and the status stays as the first decision. `test_a_claim_that_is_not_waiting_is_never_changed()` ensures claims with other statuses are not touched.

## Guardrails

### G1: Signatures cannot be forged or altered
**What must never happen:** An attacker changes any part of a token and the system accepts it.

**How code enforces it:** `check_token()` recalculates the HMAC-SHA256 signature from the token's first three parts and compares it with the token's signature using `hmac.compare_digest()`, not `==`. This constant-time comparison prevents timing attacks where the duration of the comparison reveals how many characters matched. Any mismatch returns "invalid".

**How tested:** `test_a_changed_letter_is_refused()` changes characters in the signature, decision, claim ID, and expiry, and all are refused. `test_a_link_signed_with_another_key_is_refused()` verifies a token signed with a different key is refused.

### G2: Only the first decision is recorded
**What must never happen:** Two clicks, even at exactly the same moment, both change the claim's status, or the second click overwrites the first decision.

**How code enforces it:** `record_decision()` uses one SQL UPDATE statement with a WHERE clause that includes `status = 'manager_review'`. The database evaluates this condition and updates the row count atomically. If the status is already "approved" or "rejected" when the second click arrives, the WHERE clause matches zero rows, the update does nothing, and the function returns False. No separate SELECT is performed, so two simultaneous clicks cannot both see "manager_review".

**How tested:** `test_a_second_click_changes_nothing()` calls the function twice and checks the second call returns False and the status remains unchanged. The test suite does not test true concurrency (simultaneous transactions), but the guarded UPDATE design is the standard pattern for this guarantee.

### G3: The secret key never leaves the system
**What must never happen:** The signing key appears in logs, error messages, test output, or committed files.

**How code enforces it:** `links.py` receives the key as a bytes parameter and uses it only within `hmac.new()`. It never prints, logs, or returns the key. `approvals.py` loads the key from `data/approval.key`, which is listed in `.gitignore` and created with owner-only permissions (mode 0o600). The workflow's key check at Finish ensures no key material is staged.

**How tested:** Manual review of the code and the key check command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (which finds Google API keys and LangSmith keys; approval.key is in `.gitignore` so it cannot be staged). No automated test checks this because tests cannot see what is printed to the terminal or committed to git without instrumenting those systems.
