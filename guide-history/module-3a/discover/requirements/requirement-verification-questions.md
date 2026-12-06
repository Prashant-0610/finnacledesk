# Requirement Verification Questions - Module 3a

## Questions

### 1. CSV Reading Approach
When reading `data/expense_claims.csv`, should we:
- **A) Read it fresh on every call** (recommended - simple, always current, matches handbook_search pattern)
- B) Cache it in memory and reload on file changes
- C) Load once at server startup
- D) Other (please describe)

**Recommended: A** - Reading fresh keeps the code simple and matches the handbook_search pattern. Performance is not a concern for a learning module with synthetic data.

[Answer]:A

### 2. Date Sorting
The requirement says "newest first" for dates. Should we:
- **A) Sort by expense_date** (the date the expense occurred)
- B) Sort by submitted_on (the date the claim was submitted)
- C) Sort by claim_id (assuming higher IDs are newer)
- D) Other (please describe)

**Recommended: B** - submitted_on represents when the claim entered the system, which is the most natural meaning of "newest" for claims. The test data shows submitted_on can differ from expense_date.

[Answer]:B

### 3. Error Message for Missing Asker
When there's no asker_id in the meta, what should the error say:
- **A) "No asker_id in request metadata"** (technical, clear for debugging)
- B) "Cannot determine who is asking" (user-friendly)
- C) "Authentication required" (security-focused)
- D) Other (please describe)

**Recommended: A** - This is a system error (the desk should always pass asker_id), so a technical message helps debugging.

[Answer]:A

### 4. Unknown Employee Behavior
When an asker_id doesn't exist in employees.csv, should we:
- **A) Return an empty list** (recommended - test expects this)
- B) Raise an error saying the employee is unknown
- C) Log a warning and return empty list
- D) Other (please describe)

**Recommended: A** - The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is safe: a non-existent employee has no claims.

[Answer]:A

### 5. Amount Field Format
Expense amounts in the CSV are whole numbers (e.g., 650, 900). Should we:
- **A) Return them as integers** (matches CSV, simple)
- B) Return them as floats with two decimals (e.g., 650.00)
- C) Return them as strings with currency symbol (e.g., "₹650")
- D) Other (please describe)

**Recommended: A** - Return as integers since that's how they're stored. The description will note they're in rupees.

[Answer]:A

### 6. Logging Detail
What should we log when the tool is called:
- **A) Just the asker_id** (e.g., "get_my_expense_claims called by E017")
- B) Asker and claim count (e.g., "get_my_expense_claims called by E017, returned 1 claim")
- C) No logging (the tool is simple enough)
- D) Other (please describe)

**Recommended: A** - Match the search_handbook pattern: log who called it. This helps with debugging and audit trails.

[Answer]:A

## Assumptions

1. **CSV file location**: `data/expense_claims.csv` is relative to the project folder (where the MCP server runs with `cwd=str(PROJECT_FOLDER)`)

2. **CSV format is stable**: The file has the exact columns shown in the test expectations: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on

3. **All CSV fields are returned**: The tool returns all 9 fields from the CSV row, unchanged except for type conversion (amount as int)

4. **Date format in CSV**: Dates are already in YYYY-MM-DD format in the CSV, so no conversion is needed

5. **Logging to stderr**: We'll use the existing `logger` instance in server.py, which already logs to stderr

6. **No authentication beyond asker_id**: The tool trusts that mcp_runtime.py correctly passes the asker_id; it doesn't validate the employee exists in employees.csv before filtering claims

7. **Empty Pydantic model**: An empty Pydantic BaseModel with no fields satisfies "takes no inputs"

Please review these questions and assumptions. Answer each question with A, B, C, or D (or describe your alternative). I'll use your answers to write the requirements document.
