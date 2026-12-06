# Code Generation Plan: Module 4

## File: `claim_rules.py`

### Step 1: Parse the expense date and extract claim fields
- [x] Parse `claim["expense_date"]` from string "YYYY-MM-DD" to `datetime.date` using `date.fromisoformat()`
- [x] Extract `amount`, `grade`, and `vendor` from the claim dictionary

### Step 2: Build the duplicate detection set
- [x] Create an empty set for `(normalized_vendor, date)` pairs
- [x] Iterate through `earlier_claims`
- [x] For each earlier claim, normalize the vendor (lowercase, collapse whitespace) and parse its date
- [x] Add each `(normalized_vendor, date)` tuple to the set

### Step 3: Helper function for vendor normalization
- [x] Create a helper function that takes a vendor string
- [x] Convert to lowercase, split into words, join with single spaces, and strip
- [x] This handles "CAFE AROMA", "Cafe  Aroma ", "cafe aroma" all becoming "cafe aroma"

### Step 4: Check FIN-008 (duplicate)
- [x] Normalize the current claim's vendor
- [x] Check if `(normalized_vendor, expense_date)` is in the duplicate set
- [x] Create the FIN-008 check dictionary with rule_id, name, what was checked, and pass/fail

### Step 5: Check FIN-003 (deadline)
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Compare against `rules["max_age_days"]` (30 days passes, 31 fails)
- [x] Create the FIN-003 check dictionary showing the age and limit

### Step 6: Check FIN-001 (meal limit)
- [x] Look up the meal limit for the employee's grade in `rules["meal_limit"]`
- [x] If grade is empty or not found, the check fails (no known limit)
- [x] If found, check if `amount <= limit`
- [x] Create the FIN-001 check dictionary showing amount vs limit for the grade

### Step 7: Decide the outcome based on rule priority
- [x] If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- [x] Else if FIN-003 failed (past deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- [x] Else if FIN-001 failed (over limit or no limit), return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- [x] Else all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

### Step 8: Return checks in the correct order
- [x] The `"checks"` list must be in order: FIN-001, FIN-003, FIN-008 (as shown in the tests)
- [x] All three checks are always included, showing what was compared and pass/fail status

