# Execution Plan - Module 3a

## Files to Add or Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only production file that changes.

**What will be added:**
- An empty Pydantic model `GetMyExpenseClaimsInput` to enforce zero inputs
- A helper function to read and filter `data/expense_claims.csv`
- The `@mcp.tool()` decorated function `get_my_expense_claims`

**Pattern to follow:**
The existing `search_handbook` tool shows the pattern: declare the input model, write the tool function with type hints, extract the asker with `asker_id_from(ctx)`, log the call, and return JSON.

## Tests to Run

### 1. Unit Tests
Run `uv run pytest tests/test_module3a.py` to verify:
- The tool exists and is registered with the MCP server
- It filters claims by asker (E017 sees only EXP-0033)
- Claims are sorted newest first by submitted_on date
- Each claim has all 9 expected fields
- The tool has no input parameters
- Calls without asker_id fail with an appropriate error
- Unknown employees get an empty list

### 2. Manual Verification
Run `uv run tools_check.py --as E017` and `--as E012` to see real output and verify the claim IDs match expectations.

### 3. Integration Check
Run `uv run check.py` to verify the full system still works.

## What This Plan Will NOT Do

1. **No changes to mcp_runtime.py** - It already correctly passes asker_id in the meta
2. **No changes to test files** - `tests/test_module3a.py` is locked
3. **No changes to data files** - The CSV files are given
4. **No changes to handler.py** - Module 3b will integrate the tool with the agent
5. **No web UI testing** - The chat page can't use this tool until module 3b builds the agent
6. **No new dependencies** - All needed libraries (csv, json, pathlib) are in Python's standard library
7. **No caching or optimization** - Read the CSV fresh on every call for simplicity

## Work Order

This is a single unit of work: add one tool to `finnacle_mcp_server/server.py`. The implementation will:

1. Define `GetMyExpenseClaimsInput` as an empty Pydantic BaseModel
2. Write a helper function `_read_expense_claims(asker_id: str) -> list[dict]` that:
   - Opens `data/expense_claims.csv` using Python's `csv.DictReader`
   - Filters rows where `employee_id == asker_id`
   - Converts `amount` to int
   - Sorts by `submitted_on` descending
   - Returns the list of claim dictionaries
3. Write the `get_my_expense_claims` tool function that:
   - Takes only `ctx: Context` as a parameter (no user inputs)
   - Extracts `asker_id` using `asker_id_from(ctx)`
   - Raises an error if asker_id is None
   - Logs the call with `logger.info`
   - Calls `_read_expense_claims(asker_id)`
   - Returns the list as JSON using `json.dumps`

The tool's docstring will describe what it returns, each field and its format, and that it takes no input. This description is what the AI model will see.

## Estimated Complexity
**Simple** - This is a straightforward tool following an existing pattern. The logic is: read CSV, filter, sort, return. The security comes from the architecture (asker in meta, no inputs), not from complex code.
