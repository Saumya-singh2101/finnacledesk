# Requirement Verification Questions: Module 4

## Question 1: Duplicate vendor matching
When comparing vendors for duplicates, how should we normalize spaces?

A. Strip leading/trailing spaces only, keep internal spaces as-is  
B. Collapse all consecutive spaces to a single space (recommended)  
C. Remove all spaces entirely  
D. Other (please describe)

**Recommended:** B  
**Why:** "Cafe  Aroma " (with trailing space and double internal space) should match "CAFE AROMA". Collapsing consecutive spaces to one, plus case-insensitive comparison, handles typos and OCR variations while still distinguishing "Cafe Aroma" from "CafeAroma".

[Answer]:

---

## Question 2: What counts as "30 days old"?
FIN-003 says "at most max_age_days old" where max_age_days is 30. The test says 30 days passes, 31 fails.

A. Age in days = (today - expense_date).days, so 30 passes, 31 fails (recommended)  
B. Age in days = floor((today - expense_date).total_seconds() / 86400)  
C. Other (please describe)

**Recommended:** A  
**Why:** This matches the test expectation and is the simplest calculation. With today = 2026-12-09 and expense_date = 2026-11-09, the age is exactly 30 days, which should pass.

[Answer]:

---

## Question 3: Order of refusal rules
If a claim is both a duplicate and past the deadline, which rule refuses it?

A. FIN-008 (duplicate) wins, as the tests show (recommended)  
B. FIN-003 (deadline) wins  
C. Report both and let the caller decide  
D. Other (please describe)

**Recommended:** A  
**Why:** The test `test_a_duplicate_wins_over_the_deadline` expects decided_by to be "FIN-008". Checking in order (FIN-001, FIN-003, FIN-008) and returning immediately on the first refusal gives duplicate priority.

[Answer]:

---

## Question 4: Empty or missing grade
If the grade is an empty string or not in the meal_limit dictionary, what should happen?

A. Refuse the claim  
B. Send to manager_review (recommended)  
C. Assume a default grade  
D. Other (please describe)

**Recommended:** B  
**Why:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects "manager_review". An unknown grade isn't clearly wrong (which would mean refusal), but it's not clearly fine either, so a person should decide.

[Answer]:

---

## Question 5: Check result format
Each check in the result has rule_id, name, checked, and passed. What should "checked" contain?

A. A human-readable description of what was compared (recommended)  
B. The raw values (e.g., "2500, 2500")  
C. A boolean indicating if the check ran  
D. Other (please describe)

**Recommended:** A  
**Why:** The test `test_each_check_says_what_was_compared` expects `check["checked"]` to be truthy and meaningful. Something like "₹2,600 against limit ₹2,500 for grade 3" explains what the rule checked, which helps in auditing and debugging.

[Answer]:

---

## Assumptions

1. **Date format:** The expense_date in the claim dict is a string in YYYY-MM-DD format, which we'll parse to datetime.date for comparison.

2. **Vendor normalization:** We'll normalize by converting to lowercase and collapsing consecutive whitespace to a single space, then stripping leading/trailing spaces.

3. **Check order:** We'll run all three checks (FIN-001, FIN-003, FIN-008) in that order and collect their results, then decide the outcome based on which checks passed or failed.

4. **Return immediately on refusal:** If FIN-008 fails (duplicate), return "refused" with decided_by "FIN-008". If FIN-003 fails (deadline), return "refused" with decided_by "FIN-003". Only if all three pass do we return "approved" with decided_by "AUTO-001".

5. **Manager review:** Any claim that doesn't clearly pass (over limit, unknown grade) results in "manager_review" with decided_by "" (empty string).
