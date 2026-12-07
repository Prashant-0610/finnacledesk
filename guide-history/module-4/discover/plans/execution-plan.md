# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
Replace the `NotImplementedError` in `decide_claim()` with the implementation of three rules:
- Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` for O(1) duplicate lookup
- Parse `expense_date` string to `datetime.date` object
- Check FIN-008 (duplicate), then FIN-003 (deadline), then FIN-001 (meal limit)
- Return the decision, decided_by, and all three checks

**Why only this file:** The contract is already defined in the docstring, `claim_decision.py` already calls this function and adds AUTO-001 checks, and the tests are locked.

## Tests to Run

### 1. Module 4 unit tests
`uv run pytest tests/test_module4.py` - 11 locked tests covering:
- All three rules pass → approved
- Each rule failing individually → correct decision
- Edge cases: exactly at limit, 30 vs 31 days, duplicate with different date
- Rule priority: duplicate wins over deadline

### 2. Full test suite
`uv run pytest` - All tests from earlier modules must still pass

### 3. Integration test
`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - Should result in automatic approval (AUTO-001)

### 4. Code quality
`uv run check.py` - All lines must pass

## What We Will Not Do

- **Not changing the contract:** The function signature and docstring stay as given
- **Not changing the locked tests:** `tests/test_module4.py` is locked; any extra tests go in a new file
- **Not adding AUTO-001 logic:** That's already in `claim_decision.py` which calls our function
- **Not adding new rules:** Only the three rules described: FIN-001, FIN-003, FIN-008
- **Not adding I/O:** The function stays pure with no AI calls, file reads, database queries, or clock access

## Deliverable

One function, `decide_claim()`, about 40-50 lines of Python implementing three financial rules with transparent checking.

