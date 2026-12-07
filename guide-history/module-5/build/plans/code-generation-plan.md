# Code Generation Plan: Module 5

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of the file
- [x] Add `import hashlib` for SHA256
- [x] Add `import re` for pattern validation

## Step 2: Implement sign() function
- [x] Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)` to create the HMAC
- [x] Call `.hexdigest()` to get the 64-character lowercase hex string
- [x] Return the signature

## Step 3: Implement make_token() function
- [x] Join `claim_id`, `decision`, and `str(expires_at)` with dots to create the payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `payload + "." + signature` (the four-part token)

## Step 4: Implement check_token() function
- [x] Define the token pattern regex: `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$`
- [x] Match the token against the pattern; if no match, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and provided_signature from the match groups
- [x] Convert expiry_str to an integer
- [x] Check if `now >= expiry`; if true, return `("expired", claim_id, decision)`
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Calculate the expected signature: `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_signature, provided_signature)`
- [x] If they match, return `("ok", claim_id, decision)`
- [x] If they don't match, return `("invalid", "", "")`

## Step 5: Implement record_decision() function
- [x] Execute an UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor's `rowcount` after the update
- [x] Return `True` if `rowcount == 1`, else return `False`

## Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` to check all tests including earlier modules
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Run `uv run approvals.py decide "<approve_link>"` twice to test first-click-wins
- [x] Run `uv run check.py` to verify code quality
