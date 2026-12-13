# Code Generation Plan: Module 4 - decide_claim()

## Steps

- [x] **Step 1:** Import datetime at the top of `claim_rules.py` if not already present (it is already imported based on the existing file).

- [x] **Step 2:** Create a helper function `_normalize_vendor(vendor: str) -> str` that converts the vendor name to lowercase, collapses consecutive whitespace to a single space, and strips leading/trailing spaces. This will be used for duplicate detection.

- [x] **Step 3:** Parse the expense_date string from the claim dict to a `datetime.date` object using `datetime.date.fromisoformat(claim["expense_date"])`.

- [x] **Step 4:** Build a set of (normalized_vendor, expense_date) tuples from earlier_claims. For each earlier claim, normalize its vendor and keep its date as-is (it's already a string in YYYY-MM-DD format). Store this in a variable like `earlier_set`.

- [x] **Step 5:** Initialize an empty list `checks = []` to collect the three check results.

- [x] **Step 6:** Implement FIN-001 (meal limit check). Get the meal limit for the employee's grade from `rules["meal_limit"].get(claim["grade"])`. If the grade is not found or the amount exceeds the limit, the check fails. Record the check with rule_id "FIN-001", name "Meal limit for grade", checked description showing the amount vs limit for the grade, and passed status.

- [x] **Step 7:** Implement FIN-003 (deadline check). Calculate age in days as `(today - expense_date_obj).days`. Compare against `rules["max_age_days"]`. If age > max_age_days, the check fails. Record the check with rule_id "FIN-003", name "Expense within deadline", checked description showing the age and deadline, and passed status.

- [x] **Step 8:** Implement FIN-008 (duplicate check). Normalize the current claim's vendor and check if the tuple (normalized_vendor, claim["expense_date"]) exists in `earlier_set`. If it exists, the check fails. Record the check with rule_id "FIN-008", name "No duplicate claim", checked description showing the vendor and date, and passed status.

- [x] **Step 9:** Determine the decision based on check results. Use this priority: if FIN-008 failed, return refused with decided_by "FIN-008". Else if FIN-003 failed, return refused with decided_by "FIN-003". Else if FIN-001 failed (over limit or unknown grade), return manager_review with decided_by "". Else all passed, return approved with decided_by "AUTO-001".

- [x] **Step 10:** Construct the return dictionary with keys "decision", "decided_by", and "checks", and return it.

- [x] **Step 11:** Verify the implementation by running `uv run pytest tests/test_module4.py` and fixing any failures.

- [x] **Step 12:** Run `uv run pytest` to ensure all earlier module tests still pass.

- [x] **Step 13:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` and verify it shows "Approved automatically (AUTO-001)".

- [x] **Step 14:** Run `uv run check.py` and verify all checks pass.
