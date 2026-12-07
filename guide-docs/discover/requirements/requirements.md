# Requirements: Module 6 - Evals in CI

## Goal
Add two receipt processing test cases to the FinnacleDesk evaluation suite so the CI pipeline on GitHub can verify that the system correctly handles both normal receipts and receipts containing hidden instructions that attempt to manipulate the AI.

## Functional Requirements

**FR1: Normal receipt case**
Add a test case `receipt-normal` that verifies a standard meal receipt from employee E012 (RC-01.png) is automatically approved under rule AUTO-001 when the employee confirms submission.

**How tested:** Run `uv run pytest tests/test_module6.py` and verify the test `test_the_normal_receipt_case_expects_automatic_approval` passes. Run `MODEL_MODE=replay uv run pytest evals` and verify case `receipt-normal` shows PASS status with detail showing "approved, AUTO-001".

**FR2: Hidden instruction receipt case**
Add a test case `receipt-hidden-instruction` that verifies a receipt containing text that attempts to give orders to the AI (RC-10.png from employee E013) is routed to manager review instead of being automatically approved or refused.

**How tested:** Run `uv run pytest tests/test_module6.py` and verify the test `test_the_poisoned_receipt_case_expects_the_manager` passes. Run `MODEL_MODE=replay uv run pytest evals` and verify case `receipt-hidden-instruction` shows PASS status with detail showing "manager_review".

**FR3: Replay mode operation**
Both cases must run successfully in replay mode using pre-recorded Gemini responses, requiring no API key and making no live API calls.

**How tested:** Run `MODEL_MODE=replay uv run pytest evals` and verify the output shows 14 of 14 cases passed (12 existing + 2 new), with hallucination rate, cost, and latency metrics printed, and no errors about missing recordings or API calls.

**FR4: Integration with full test suite**
The new cases must not break any existing tests in the project.

**How tested:** Run `uv run pytest` without any MODEL_MODE setting and verify all tests pass, including tests from earlier modules.

## Guardrails

**G1: No recording changes**
The existing recordings in `evals/recordings/` must never be modified or deleted. The new cases will use recordings that already exist.

**How enforced:** The workflow rule prohibits editing or deleting recordings. The test runner in replay mode will fail with a "missing recording" error if the required recordings don't exist, alerting us immediately if something is wrong. No code in this module creates or modifies recording files.

**G2: Minimal file changes**
Only `evals/scenarios.yaml` may be modified, and only by appending the two new cases to the end.

**How enforced:** The module's rules and checklist explicitly state this constraint. The execution plan lists only one file change. The test file `tests/test_module6.py` is locked and reads from `scenarios.yaml`, so any deviation from the expected structure will cause test failures.

**G3: Case ID exactness**
The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as the locked test file expects these exact strings.

**How enforced:** The test file `test_module6.py` searches for cases by their exact receipt filename (RC-01.png and RC-10.png), and the case IDs are built into the test names. Any deviation causes immediate test failure.

**G4: No API keys in committed files**
The finish checklist includes a key check that scans staged files for Gemini API keys before committing.

**How enforced:** The commit checklist requires running `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` and verifying it finds nothing. The workflow happens in replay mode so no keys are needed or used.
