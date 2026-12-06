# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool returns the asker's expense claims
The tool reads `data/expense_claims.csv` and returns all claims where `employee_id` matches the asker, as a JSON list of objects. Each object contains all 8 CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that E017 sees only EXP-0033.

### FR2: Claims are ordered newest first by expense date
Claims are sorted by `expense_date` in descending order, so the most recent expense appears first.

**Test:** `test_claims_come_newest_first` checks that E012's claims are ordered EXP-0031 (2026-12-02), then EXP-0027 (2026-11-20).

### FR3: All required fields are present
Each claim object includes all 8 fields from the CSV. Dates are formatted as YYYY-MM-DD strings. Amounts are integers (rupees). Empty fields (like `decided_by` for pending claims) are returned as empty strings.

**Test:** `test_each_claim_has_the_described_fields` verifies all 8 fields exist and that `expense_date` matches the format "2026-12-07".

### FR4: Unknown employees receive empty list
If the asker's employee_id is not found in the claims CSV, return an empty list (not an error).

**Test:** `test_an_unknown_employee_gets_no_claims` checks that E999 gets `[]`.

### FR5: Tool takes no input parameters
The tool accepts no arguments. The AI model cannot specify an employee_id in the tool call, preventing it from requesting another employee's data.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

## Guardrails

### G1: Asker identity comes from system context only
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr()`. The `asker_id` is passed in the request's `_meta` by the desk's runtime (`mcp_runtime.py`), never from the AI model's arguments. This prevents the model from requesting another employee's claims.

**Enforcement:** The tool has no input parameters. The asker is read with `asker_id_from(ctx)`, which uses `getattr(ctx.request_context.meta, "asker_id", None)`.

**Test:** Manual inspection of the tool's signature and the test `test_the_tool_takes_no_inputs`.

### G2: Missing asker causes immediate failure
If `asker_id` is missing from the request (None), the tool raises a RuntimeError with a message containing "asker". The tool does not return data or an empty list; it fails loudly.

**Enforcement:** Check `if asker_id is None: raise RuntimeError("No asker_id in request")` at the start of the tool.

**Test:** `test_a_call_with_no_asker_is_refused` verifies that calling the tool without an asker returns `isError=True` and the error message contains "asker".

### G3: No logging to stdout
All logging uses `logger.error()` or similar, writing to standard error. Standard output is reserved for MCP protocol messages; a print statement would break the connection.

**Enforcement:** Use `logger = logging.getLogger(__name__)` and log with `logger.info()`. Never call `print()`.

**Test:** Manual code review and successful test execution (the MCP server responds correctly).

## Summary

This module adds one secure tool for private data. The tool enforces the finance rule: an employee sees only their own claims. The design prevents the AI model from bypassing this rule by requiring that the asker's identity comes from the system, not from the model's arguments.
