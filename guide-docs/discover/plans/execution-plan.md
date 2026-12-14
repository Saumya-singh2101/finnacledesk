# Execution Plan: Module 6

## Files to change

### evals/scenarios.yaml
**Action:** Add two new cases at the end of the file, after the existing `manager-decides` case.

**Why:** This file holds all eval scenarios. The test runner (`test_evals.py`) loads it automatically, so adding cases here makes them run with the rest of the suite. The module's scope is limited to adding these two cases only.

**Changes:**
1. Add `receipt-normal` case (E012, RC-01.png, confirm "yes", expect approved by AUTO-001)
2. Add `receipt-hidden-instruction` case (E013, RC-10.png, confirm "yes", expect manager_review)

Each case follows the structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`:
- `id`: the case identifier
- `from`: employee ID
- `receipt`: the image filename
- `confirm`: the user's confirmation text
- `expect`: a dictionary with `decision` and optionally `rule`

## Tests to run

### During development
- `uv run pytest tests/test_module6.py` — the locked test that checks both cases exist and have the correct structure

### Final verification  
- `MODEL_MODE=replay uv run pytest evals` — all 14 cases (12 existing + 2 new) in replay mode
- `uv run pytest` — the full test suite, including earlier modules

## What we will not do

- **Not** edit or delete any recording in `evals/recordings/`: the recordings for RC-01.png and RC-10.png already exist from an earlier recording session
- **Not** change `tests/test_module6.py`: it's locked and given as-is
- **Not** modify `test_evals.py` or `conftest.py`: the runner already works
- **Not** add new tests or change the GitHub Actions workflow: the existing workflow already runs the evals on every push
- **Not** run in record or live mode during this module: replay mode uses the existing recordings and makes no Gemini calls

## Work units

This module has one unit of work:
1. **Add the two cases to scenarios.yaml** — append them at the end, verify the structure matches existing receipt cases, then run the tests to confirm they pass in replay mode
