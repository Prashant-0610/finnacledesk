# Requirements Verification Questions: Module 4

## Question 1: Duplicate detection with vendor normalization

When comparing vendors for duplicates, should "Cafe Aroma", "CAFE AROMA", "cafe  aroma" (double space), and " Cafe Aroma " (leading/trailing spaces) all be treated as the same vendor?

**Options:**
- A. Yes, normalize by converting to lowercase and collapsing all whitespace to single spaces, then trim *(Recommended)*
- B. Yes, but only ignore case (capitals vs lowercase)
- C. No, vendors must match exactly as written
- D. Other (please describe)

**Why A:** The test shows `"CAFE AROMA"` matching `"Cafe  Aroma "`, which requires both case-insensitivity and whitespace normalization. This is safer for employees (prevents accidental duplicates from formatting differences) and matches how people naturally think of vendor names.

[Answer]:

---

## Question 2: Order of rule checking

The docstring says "in this order" for the three rules. Should duplicate checking (FIN-008) happen before the deadline check (FIN-003), so a duplicate that's also late is refused as "FIN-008" not "FIN-003"?

**Options:**
- A. Yes, check duplicates first (FIN-008), then deadline (FIN-003), then meal limit (FIN-001) *(Recommended)*
- B. No, check in the order listed in the docstring: meal limit, deadline, duplicates
- C. Check all three rules every time and report all failures
- D. Other (please describe)

**Why A:** The test `test_a_duplicate_wins_over_the_deadline()` explicitly checks that a claim that is both duplicate and late is decided by FIN-008. This means duplicates are checked first. Checking duplicates early makes sense: if it's already filed, we don't need to check anything else.

[Answer]:

---

## Question 3: Expense date format

The `expense_date` arrives as a string in "YYYY-MM-DD" format. Should the function parse it to a `date` object to compare against `today`?

**Options:**
- A. Yes, parse the string to `datetime.date` using `date.fromisoformat()` *(Recommended)*
- B. No, the caller should pass a date object (change the contract)
- C. Accept either string or date object
- D. Other (please describe)

**Why A:** The docstring shows `expense_date` as "(YYYY-MM-DD)" suggesting a string, and the rule says "compare dates as dates", so we parse once at the start. This matches what the tests send.

[Answer]:

---

## Question 4: What "checked" should contain

Each check dictionary needs a "checked" field showing what was compared. Should this be a human-readable sentence like `"₹1,200 against limit of ₹2,500 for grade 3"` or simpler like `"1200 <= 2500"`?

**Options:**
- A. Human-readable sentence with currency symbols and context *(Recommended)*
- B. Simple comparison with numbers only
- C. Just the values without the comparison operator
- D. Other (please describe)

**Why A:** The test `test_each_check_says_what_was_compared()` requires that `check["checked"]` is truthy (not empty), and looking at `claim_decision.py`'s AUTO-001 checks, they use descriptive sentences. This helps the manager understand what was compared if they review the decision later.

[Answer]:

---

## Assumptions

1. **Build the duplicate set once at the start** of the function by iterating through `earlier_claims` and adding `(normalized_vendor, date)` tuples to a set. This makes each duplicate check O(1) instead of O(n).

2. **A claim with an unknown grade** (empty string `""` or not in the `meal_limit` dictionary) goes to `"manager_review"` with `decided_by=""`, never to approval. This follows the safety principle: anything unclear goes to a person.

3. **The three checks are always returned** in the `"checks"` list, in order: FIN-001, FIN-003, FIN-008. Each shows what was checked and whether it passed, even if an earlier rule already decided the outcome. This gives complete visibility into all three rules.

4. **If all three rules pass**, the decision is `"approved"` with `decided_by="AUTO-001"`. The AUTO-001 check is added by `claim_decision.py`, not by `decide_claim()`.

5. **Date comparison:** A claim is at most `max_age_days` old if `(today - expense_date).days <= max_age_days`. So 30 days old passes (day 0 to day 30 is 31 dates), but 31 days old fails.

Please fill in your answers above, or let me know if these assumptions are correct and I should proceed.
