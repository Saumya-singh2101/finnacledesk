# Execution Plan: Module 4 - Claim Decision in Code

## Files to Change

### 1. `claim_rules.py`
Replace the `NotImplementedError` in `decide_claim()` with the implementation of three business rules:
- **FIN-001:** Check meal limit by grade
- **FIN-003:** Check 30-day deadline  
- **FIN-008:** Check for duplicates

The function will:
1. Parse the expense_date string to a date object
2. Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) duplicate lookup
3. Run all three checks in order, recording each result
4. Decide the outcome based on which checks passed: refuse if duplicate or late, manager review if over limit or unknown grade, approve if all three pass

## Tests to Run

### Module 4 tests
`uv run pytest tests/test_module4.py` - all 11 tests in the locked test file must pass.

### All project tests
`uv run pytest` - verify that the new code doesn't break earlier modules.

### Integration test
`uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` - should result in "Approved automatically (AUTO-001)".

### Code quality
`uv run check.py` - all checks must pass.

## What We Will Not Do

- **No changes to the locked test file** `tests/test_module4.py`
- **No changes to given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- **No AI calls, file I/O, or database access** inside `decide_claim()` - it stays pure
- **No extra features** beyond the three rules (FIN-001, FIN-003, FIN-008)
- **No optimization** for the duplicate check beyond building the set once
- **No validation** of input data format - the function trusts its caller to provide valid data

## Unit of Work

This module has one deliverable: the `decide_claim()` function in `claim_rules.py`. The function is approximately 50-70 lines including comments and check construction.
