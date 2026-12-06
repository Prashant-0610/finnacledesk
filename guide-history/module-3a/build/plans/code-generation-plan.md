# Code Generation Plan - Module 3a

## Steps

### Step 1: Add the Empty Input Model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] It inherits from `BaseModel`
- [x] It has no fields (empty class body or `pass` statement)
- [x] Add a docstring: "The checked input of get_my_expense_claims. No fields: the model cannot name an employee."

**Why:** This Pydantic model enforces that the tool accepts zero arguments. FastMCP will validate against this schema and reject any attempt to pass arguments.

### Step 2: Add the CSV Reading Helper Function
- [x] Add function `_read_expense_claims(asker_id: str) -> list[dict]` before the tool decorator
- [x] Import `csv` from the standard library at the top
- [x] Import `Path` from `pathlib` at the top
- [x] Open `data/expense_claims.csv` relative to the server's working directory
- [x] Use `csv.DictReader` to read all rows
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Convert `row["amount"]` from string to int for each filtered row
- [x] Sort the filtered list by `row["submitted_on"]` in descending order (newest first)
- [x] Return the sorted list of dictionaries

**Why:** Separating CSV reading into a helper function keeps the tool function clean and makes the logic testable. We read fresh on every call (no caching) for simplicity, matching the handbook_search pattern.

### Step 3: Add the Tool Function
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Add comprehensive docstring describing:
  - What the tool does (returns the calling employee's expense claims)
  - That it takes NO input
  - What it returns: JSON list of claims, newest first
  - Each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (integer in rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] Extract asker with `asker_id = asker_id_from(ctx)`
- [x] Check if `asker_id is None` and raise `ValueError("No asker_id in request metadata")` if true
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Call `claims = _read_expense_claims(asker_id)`
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** The tool function is thin: it extracts the asker, checks for errors, logs, delegates to the helper, and returns JSON. The docstring is what the AI model sees, so it must be complete and accurate.

### Step 4: Verify Imports
- [x] Check that `import csv` is added
- [x] Check that `from pathlib import Path` is added
- [x] Verify no other imports are needed (json, logging, typing, BaseModel, Field, Context, FastMCP are already imported)

**Why:** The code won't run if imports are missing. csv and Path are standard library modules needed for reading the CSV file.

### Step 5: Run Unit Tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Verify all 7 tests pass
- [x] Copy the summary line showing "7 passed"

**Why:** The tests verify the tool is correctly registered, filters by asker, sorts properly, has the right fields, has no inputs, and handles errors.

### Step 6: Run Manual Verification
- [x] Run `uv run tools_check.py --as E017`
- [x] Verify output shows only claim EXP-0033
- [x] Run `uv run tools_check.py --as E012`
- [x] Verify output shows claims EXP-0031 and EXP-0027 in that order

**Why:** Manual verification confirms the tool works through the full MCP protocol and returns the expected data for specific employees.

### Step 7: Run Integration Check
- [x] Run `uv run check.py`
- [x] Verify every line shows PASS
- [x] Copy the output

**Why:** This ensures the new tool doesn't break any existing functionality.

### Step 8: Verify No Stdout Pollution
- [x] Review the code to confirm no `print()` statements were added
- [x] Verify all logging uses `logger.info()` or similar (which writes to stderr)

**Why:** The MCP server communicates over stdout using JSON-RPC. Any print to stdout breaks the protocol.

## Notes

**Security principle:** The asker_id comes from `ctx.request_context.meta`, which is set by `mcp_runtime.py` based on the desk's authentication, never from tool arguments that the AI model writes. Even if the model hallucinates arguments, the empty input schema rejects them.

**Sorting detail:** Python's `sorted()` with `reverse=True` sorts dates lexicographically, which works correctly for YYYY-MM-DD format strings.

**Error handling:** We only need to check for missing asker_id. Unknown employees naturally get empty lists (no matching claims), which the test expects.
