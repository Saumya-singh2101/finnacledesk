"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name for duplicate matching: lowercase, collapse spaces, strip."""
    import re
    normalized = vendor.lower()
    normalized = re.sub(r'\s+', ' ', normalized)
    return normalized.strip()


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
    # Step 3: Parse expense_date to a date object
    expense_date_obj = date.fromisoformat(claim["expense_date"])
    
    # Step 4: Build set of (normalized_vendor, date) from earlier claims for O(1) duplicate lookup
    earlier_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }
    
    # Step 5: Initialize checks list
    checks = []
    
    # Step 6: FIN-001 - Meal limit check
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    
    if limit is None:
        # Unknown grade
        fin001_passed = False
        checked_001 = f"Grade '{grade}' not found in meal limits"
    else:
        fin001_passed = amount <= limit
        checked_001 = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_001,
        "passed": fin001_passed
    })
    
    # Step 7: FIN-003 - Deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date_obj).days
    fin003_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": f"{age_days} days old, deadline is {max_age_days} days",
        "passed": fin003_passed
    })
    
    # Step 8: FIN-008 - Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008_passed = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": f"Vendor '{claim['vendor']}' on {claim['expense_date']}",
        "passed": fin008_passed
    })
    
    # Step 9: Determine decision based on priority
    if not fin008_passed:
        # Duplicate - refuse with FIN-008
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Past deadline - refuse with FIN-003
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Over limit or unknown grade - manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three passed - approve
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 10: Return result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
