"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date, datetime


def normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip whitespace, collapse spaces, lowercase."""
    return " ".join(vendor.split()).lower()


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
    # Parse expense_date from string to date object
    try:
        expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
        age_days = (today - expense_date).days
        date_valid = True
    except (ValueError, KeyError, TypeError):
        expense_date = None
        age_days = None
        date_valid = False
    
    # Build duplicate lookup set: (normalized_vendor, date) pairs
    earlier_set = set()
    for earlier in earlier_claims:
        norm_vendor = normalize_vendor(earlier.get("vendor", ""))
        earlier_set.add((norm_vendor, earlier.get("expense_date", "")))
    
    # Check FIN-001: Meal limit by grade
    grade = claim.get("grade", "")
    meal_limits = rules.get("meal_limit", {})
    amount = claim.get("amount", 0)
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"Amount: {amount}, Grade {grade} limit: {limit}"
    else:
        fin001_passed = False
        fin001_checked = f"Amount: {amount}, No limit known for grade '{grade}'"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Check FIN-003: Deadline
    max_age_days = rules.get("max_age_days", 30)
    
    if date_valid:
        fin003_passed = age_days <= max_age_days
        fin003_checked = f"Expense date: {claim['expense_date']}, Age: {age_days} days, Deadline: {max_age_days} days"
    else:
        fin003_passed = False
        fin003_checked = "Invalid expense date format"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Claim submitted within deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Check FIN-008: Duplicate detection
    current_vendor_norm = normalize_vendor(claim.get("vendor", ""))
    current_date = claim.get("expense_date", "")
    is_duplicate = (current_vendor_norm, current_date) in earlier_set
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": f"Vendor: {claim.get('vendor', '')}, Date: {current_date}, Found in earlier claims: {'Yes' if is_duplicate else 'No'}",
        "passed": not is_duplicate
    }
    
    # Determine decision and decided_by with priority
    checks = [fin001_check, fin003_check, fin008_check]
    
    if not fin008_check["passed"]:
        # Duplicate: refused by FIN-008
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_check["passed"]:
        # Past deadline: refused by FIN-003
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_check["passed"]:
        # Over limit or unknown grade: manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All checks passed: approved
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
