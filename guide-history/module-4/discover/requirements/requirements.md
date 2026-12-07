# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, using three financial rules in plain Python. The decision must be made in code, never by an AI, so it cannot be manipulated by text on a receipt.

## Functional Requirements

### FR-1: Meal limit by grade (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively. A claim at exactly the limit passes. A claim one rupee over the limit goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`

### FR-2: 30-day deadline (FIN-003)
The expense date must be at most 30 days before today. A claim 30 days old passes; 31 days old is refused with `decided_by="FIN-003"`. Dates are compared as `datetime.date` objects, never as text.

**Test:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`

### FR-3: Duplicate detection (FIN-008)
A claim is refused if the employee has already filed a claim with the same vendor and expense date. Vendors match ignoring capitals and extra whitespace: "Cafe Aroma", "CAFE AROMA", and "cafe  aroma" are the same vendor. The function builds a set of `(normalized_vendor, date)` pairs once at the start for O(1) duplicate lookups.

**Test:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`

### FR-4: Rule checking order
Duplicates are checked first (FIN-008), then deadline (FIN-003), then meal limit (FIN-001). If a claim is both a duplicate and past the deadline, it is refused as "FIN-008". All three checks are recorded in the result, showing what was compared and whether each passed.

**Test:** `test_a_duplicate_wins_over_the_deadline()`

### FR-5: Approval only when clearly fine
A claim is approved (`decided_by="AUTO-001"`) only if all three rules pass. Anything unclear goes to manager review with `decided_by=""`, never to approval. For example: a claim over the limit, or a grade with no known limit.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager()`, `test_a_claim_that_passes_all_three_rules_is_approved()`

## Guardrails

**G-1: Pure function, no I/O**  
`decide_claim()` must not call an AI, read files, query the database, or check the clock. Everything it needs arrives as arguments. This makes it easy to test and impossible to fool with prompt injection.  
**Enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today` as arguments. No imports of network, file, or AI libraries.

**G-2: Conservative decision-making**  
Any ambiguity or missing data results in `"manager_review"`, never `"approved"`. An unknown grade, a claim over the limit, or any other unclear situation goes to a person.  
**Enforcement:** The code explicitly checks for empty grade or missing grade in the `meal_limit` dictionary before approving.

**G-3: Transparent checking**  
Every decision includes all three checks with what was compared and whether it passed. This creates an audit trail showing exactly why a claim was approved, refused, or sent to review.  
**Enforcement:** The returned `"checks"` list always contains three dictionaries, one per rule, each with `rule_id`, `name`, `checked`, and `passed`.

## How Requirements Will Be Tested

- **Unit tests:** `uv run pytest tests/test_module4.py` passes all 11 locked tests covering each rule, edge cases, and the checking order.
- **Integration test:** Filing receipt RC-14 as employee E012 results in automatic approval (AUTO-001).
- **Full test suite:** `uv run pytest` passes every test from earlier modules.
- **Code quality:** `uv run check.py` passes every line.

