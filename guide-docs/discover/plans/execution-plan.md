# Execution Plan - Module 3a: Expense Claims Tool

## Files to change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool (after the comment "# Module 3a: add the get_my_expense_claims tool below this line").

**What will be added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- The `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes no input arguments (enforced by the empty Pydantic model)
  - Takes a `ctx: Context` parameter to access request metadata
  - Has a docstring describing what it returns, all 8 fields with formats, and that it takes no input
  - Reads the asker with `asker_id = asker_id_from(ctx)`
  - Raises RuntimeError if asker_id is None
  - Opens and reads `data/expense_claims.csv`
  - Filters claims where employee_id matches asker_id
  - Sorts the filtered claims by expense_date descending
  - Returns the claims as a JSON string using `json.dumps()`
  - Logs the call to stderr using `logger.info()`

## Tests to run

The module provides locked tests in `tests/test_module3a.py` that will verify:
1. The tool exists in the MCP server
2. An employee sees only their own claims (E017 sees only EXP-0033)
3. Claims are sorted newest first by expense_date (E012 sees EXP-0031, then EXP-0027)
4. Each claim has all 8 required fields with correct format
5. The tool accepts no input parameters
6. A call with no asker is refused with an error
7. Unknown employees get an empty list

Additional verification:
- `uv run tools_check.py --as E017` to manually verify the tool works
- `uv run tools_check.py --as E012` to check another employee
- `uv run check.py` to verify the whole desk still works

## What will NOT be done

- No changes to `mcp_runtime.py` (already handles passing asker_id in _meta)
- No changes to `handler.py` (Module 3b will add the agent that uses this tool)
- No changes to the locked test file `tests/test_module3a.py`
- No changes to data files `data/expense_claims.csv` or `data/employees.csv`
- No changes to `pyproject.toml` (mcp 1.30.0 is already pinned)
- No caching of CSV data (read the file on every call for simplicity)
- No validation of CSV format beyond basic reading

## Work estimate

This is a single unit of work: add one tool function to one file, following the existing pattern of `search_handbook`. The implementation is straightforward CSV reading with filtering and sorting.
