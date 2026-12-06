"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse the expense date and extract claim fields
    expense_date = date.fromisoformat(claim["expense_date"])
    amount = float(claim["amount"])
    grade = claim["grade"].strip()
    vendor = claim["vendor"]
    
    # Step 2 & 3: Build the duplicate detection set with normalized vendors
    def normalize_vendor(v: str) -> str:
        """Normalize vendor name: lowercase, collapse whitespace, trim."""
        return " ".join(v.lower().split())
    
    earlier_set = set()
    for earlier in earlier_claims:
        earlier_vendor_norm = normalize_vendor(earlier["vendor"])
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_set.add((earlier_vendor_norm, earlier_date))
    
    # Normalize current claim's vendor
    vendor_norm = normalize_vendor(vendor)
    
    # Step 4: Check FIN-008 (duplicate)
    is_duplicate = (vendor_norm, expense_date) in earlier_set
    check_duplicate = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": f"vendor '{vendor}' on {expense_date} against {len(earlier_claims)} earlier claim(s)",
        "passed": not is_duplicate
    }
    
    # Step 5: Check FIN-003 (deadline)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    within_deadline = age_days <= max_age
    check_deadline = {
        "rule_id": "FIN-003",
        "name": "Within the deadline",
        "checked": f"{age_days} days old, limit is {max_age} days",
        "passed": within_deadline
    }
    
    # Step 6: Check FIN-001 (meal limit)
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade) if grade else None
    within_limit = limit is not None and amount <= limit
    
    if grade and limit is not None:
        checked_msg = f"₹{amount:,.2f} against limit of ₹{limit:,.2f} for grade {grade}"
    elif grade:
        checked_msg = f"grade {grade} has no known meal limit"
    else:
        checked_msg = "no grade provided"
    
    check_meal_limit = {
        "rule_id": "FIN-001",
        "name": "Within meal limit for grade",
        "checked": checked_msg,
        "passed": within_limit
    }
    
    # Step 7: Decide the outcome based on rule priority
    # Order: FIN-008 (duplicate) > FIN-003 (deadline) > FIN-001 (meal limit)
    if is_duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not within_deadline:
        decision = "refused"
        decided_by = "FIN-003"
    elif not within_limit:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 8: Return checks in the correct order: FIN-001, FIN-003, FIN-008
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": [check_meal_limit, check_deadline, check_duplicate]
    }
