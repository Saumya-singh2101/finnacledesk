# Requirements: Module 4 - Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to enforce three business rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate) in pure Python, with no AI calls, file access, or database queries. The function receives all needed data as arguments, making it testable and impossible to fool with crafted receipt text.

## Functional Requirements

### FR-1: Meal limit by grade (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. The limits come from the rules dict: grade "1" is ₹1,500, grade "2" is ₹2,000, grade "3" is ₹2,500. A claim at exactly the limit passes. One rupee over the limit goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`

### FR-2: Unknown grade handling
If the grade is an empty string or not found in the meal_limit dictionary, the claim goes to manager review (decision "manager_review", decided_by ""), never to approval or refusal. We don't know if it's wrong, so a person decides.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR-3: 30-day deadline (FIN-003)
The expense must be at most `max_age_days` old (30 days). Age is calculated as `(today - expense_date).days`. An expense exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, never as strings.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR-4: Duplicate detection (FIN-008)
A claim is a duplicate if an earlier claim from the same employee has the same vendor and expense date. Vendor matching ignores case and collapses consecutive spaces: "Cafe  Aroma " matches "CAFE AROMA". The function builds a set of (normalized_vendor, date) pairs from `earlier_claims` once at the start, so each duplicate check is a single O(1) lookup regardless of how many earlier claims exist.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR-5: Rule priority
All three checks run and their results are recorded. The decision is made based on this priority:
1. If FIN-008 fails (duplicate), refuse with decided_by "FIN-008"
2. Else if FIN-003 fails (deadline), refuse with decided_by "FIN-003"  
3. Else if FIN-001 fails (over limit or unknown grade), send to manager review with decided_by ""
4. Else if all three pass, approve with decided_by "AUTO-001"

A duplicate wins over a deadline failure.

**Test:** `test_a_duplicate_wins_over_the_deadline`

### FR-6: Check details
Each check in the result includes:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: human-readable rule name
- `checked`: a string describing what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")
- `passed`: True if the check passed, False otherwise

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G-1: Pure function (no side effects)**  
`decide_claim()` must not call AI models, read files, query databases, or access the system clock. Everything it needs arrives as arguments. This makes the function deterministic, easy to test, and immune to prompt injection attacks hidden in receipt text.

**How enforced:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today` as parameters. The implementation uses only standard Python data structures and the `datetime` module for date parsing and comparison.

**G-2: Conservative approval**  
Anything not clearly fine goes to manager review, never to approval. Over-limit claims, unknown grades, and any unexpected data result in "manager_review". Only claims that definitively pass all three rules are approved.

**How enforced:** The decision logic explicitly checks for unknown grades and over-limit amounts, returning "manager_review" for both. The function returns "approved" only when all three checks have `passed=True`.

**G-3: Explicit refusals**  
Only FIN-003 (deadline) and FIN-008 (duplicate) result in outright refusal. These rules have clear boundaries: a claim is either within 30 days or it isn't, and either a duplicate or not.

**How enforced:** The function returns `decision="refused"` only when FIN-003 or FIN-008 fails, with the failing rule's ID in `decided_by`.

## Testing

All tests are in the locked file `tests/test_module4.py`. The module is complete when:
1. `uv run pytest tests/test_module4.py` passes all tests
2. `uv run pytest` passes all tests including earlier modules
3. Filing receipt RC-14 as employee E012 results in automatic approval (AUTO-001)
4. `uv run check.py` passes every line
