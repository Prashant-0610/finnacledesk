# Execution Plan: Module 5

## Files to change
1. **`links.py`** — Fill in the four functions: `sign()`, `make_token()`, `check_token()`, `record_decision()`

## Files that will NOT change
- `approvals.py` (given, calls our functions)
- `approval_pages.py` (given, the manager's web pages)
- `tests/test_module5.py` (locked test file)
- All other project files

## Implementation order

### Step 1: Implement `sign()`
Add the HMAC-SHA256 signature function. This is the foundation: the other functions will call it.

**What it does:** Takes a payload string and a key (bytes), encodes the payload as UTF-8, computes HMAC-SHA256, and returns the signature as 64 lowercase hex characters.

**Why first:** `make_token()` and `check_token()` both need this, so it comes first.

### Step 2: Implement `make_token()`
Build a token from its four parts: claim_id, decision, expires_at (integer), and the signature of the first three parts.

**What it does:** Joins the first three parts with dots, calls `sign()` to get the signature, and returns the complete token.

**Why second:** This creates tokens. We'll need it working before we can test `check_token()`.

### Step 3: Implement `check_token()`
Validate a token's format, signature, and expiry.

**What it does:**
- Parse the token into four parts (split on dots)
- Validate each part's format (claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex)
- If the format is invalid, return `("invalid", "", "")`
- Recalculate the signature for the first three parts
- Compare it with the token's signature using `hmac.compare_digest()`
- If they don't match, return `("invalid", "", "")`
- If `now >= expires_at`, return `("expired", claim_id, decision)`
- Otherwise return `("ok", claim_id, decision)`

**Why third:** This uses both `sign()` and validates tokens created by `make_token()`, so it comes after those two.

### Step 4: Implement `record_decision()`
Record the manager's decision with the "first click wins" guarantee.

**What it does:** Execute one SQL UPDATE that sets `status = new_status` and `decided_by = 'manager'` WHERE `claim_id = ?` AND `status = 'manager_review'`. Check the cursor's `rowcount`: if it's 1, return `True` (this click was first); if it's 0, return `False` (already decided or claim doesn't exist). Don't commit.

**Why last:** This is independent of the token functions and touches the database, so it's separate. We implement it last because the first three functions form one logical unit.

## Tests we will run

1. **`uv run pytest tests/test_module5.py`** — The locked tests for this module. They test all four functions directly.

2. **`uv run pytest`** — All tests, including earlier modules, to ensure nothing broke.

3. **`uv run approvals.py list`** — Show a waiting claim with its Approve and Reject links (RC-10 from Module 4, or file it if needed).

4. **`uv run approvals.py decide "<approve link>"`** — Record a decision and verify "Decision recorded: approved", then run it again and verify "Decision already recorded".

5. **`uv run check.py`** — All validation checks, including that `data/approval.key` is in `.gitignore`.

## What we will NOT do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or error handling beyond what the function signatures require
- Create new database tables or modify the schema
- Add extra validation beyond what the requirements specify
- Build a web UI or CLI beyond what already exists

## Summary
This is a focused module: four small functions in one file. The cryptographic functions (`sign()`, `make_token()`, `check_token()`) are pure functions with no side effects. The database function (`record_decision()`) is one guarded UPDATE. The tests are already written, so we know exactly what success looks like.
