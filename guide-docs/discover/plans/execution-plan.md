# Execution Plan: Module 5

## Files to change

### 1. `links.py`
Fill in the four empty functions with their implementations. This is the only file that changes.

**What I'll add:**
- Import `hmac` and `hashlib` modules at the top
- Import `re` for pattern validation in `check_token()`
- `sign()`: create HMAC-SHA256 signature using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`
- `make_token()`: join the three parts with dots, sign them, return the four-part token
- `check_token()`: validate format with regex, verify signature with `hmac.compare_digest()`, check expiry, return appropriate tuple
- `record_decision()`: execute one UPDATE with WHERE clause including `status = 'manager_review'`, return True if rowcount is 1

## Tests I'll run

1. **`uv run pytest tests/test_module5.py`** — the locked tests for this module's four functions
2. **`uv run pytest`** — all tests including earlier modules, to ensure nothing broke
3. **`uv run approvals.py list`** — show waiting claims with links (file RC-10 as E013 if needed)
4. **`uv run approvals.py decide "<approve_link>"`** — record a decision, run again to verify "already recorded"
5. **`uv run check.py`** — code quality and style checks

## What I will not do

- Change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (all given and working)
- Add logging or print statements in `links.py` (the key must never be logged)
- Commit the secret key file `data/approval.key` (already in .gitignore)
- Read the status separately before the UPDATE in `record_decision()` (would create a race condition)
- Use `==` for signature comparison (must use `hmac.compare_digest()` for constant-time comparison)
- Test through the web server in this module (the terminal commands and pytest are sufficient)
