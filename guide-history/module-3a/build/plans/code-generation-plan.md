# Module 3a: Code Generation Plan

## Steps

### Step 1: Import the csv module
- [x] Add `import csv` at the top of `server.py` with the other standard library imports
- [x] Add `from pathlib import Path` for file path handling

**Why:** We need csv.DictReader to parse the expense claims CSV file, and Path for robust file path construction.

### Step 2: Create the empty input model
- [x] Define `class GetMyExpenseClaimsInput(BaseModel):` with `pass` as its body
- [x] Add a docstring: "No inputs: the asker's identity comes from the system, not the model."

**Why:** This Pydantic model enforces that the tool accepts no arguments. The model has no way to specify an employee ID, ensuring the guardrail that prevents cross-employee data access.

### Step 3: Create helper function to load claims
- [x] Define `def _load_expense_claims() -> list[dict]:` that reads `data/expense_claims.csv`
- [x] Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` for the file path
- [x] Open the file and use `csv.DictReader` to parse it
- [x] Return the list of claim dictionaries
- [x] Handle the file not existing gracefully (return empty list if missing)

**Why:** Separating data loading makes the tool function cleaner and testable. The path calculation works regardless of where the server process starts.

### Step 4: Create the tool function
- [x] Define the function with signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add the `@mcp.tool()` decorator above it
- [x] Write the docstring for the AI model describing what it returns, the 8 fields, their formats, and that it takes no input

**Why:** The decorator registers the function as an MCP tool. The docstring is what the AI model sees, so it must clearly describe the data format (dates as YYYY-MM-DD, amounts in rupees).

### Step 5: Read and validate the asker
- [x] Get asker_id: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if asker_id is None or empty string
- [x] If missing, raise `ValueError("Authentication required")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** This enforces guardrail G2 (reject calls without authentication). Using getattr() safely accesses the meta object attribute. Logging to logger.info() writes to stderr, protecting the MCP stdout channel.

### Step 6: Load and filter claims
- [x] Call `all_claims = _load_expense_claims()`
- [x] Filter: `my_claims = [c for c in all_claims if c.get("employee_id") == asker_id]`

**Why:** This enforces the core security requirement: only return claims where employee_id matches the asker.

### Step 7: Select and format fields
- [x] For each claim, build a dict with exactly these 8 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`
- [x] Convert `amount` to int: `int(claim["amount"])`
- [x] Keep other fields as strings from the CSV

**Why:** The test expects these exact 8 fields. The amount comes from CSV as a string but should be numeric.

### Step 8: Sort by date newest first
- [x] Sort the claims list: `my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)`

**Why:** The requirement specifies "newest first", meaning most recent submission date appears first. The test for E012 expects [EXP-0031, EXP-0027].

### Step 9: Return as JSON
- [x] Use `json.dumps(my_claims, ensure_ascii=False)` to return the result
- [x] Return type is `str` (MCP tools return text)

**Why:** MCP tools return string content. The ensure_ascii=False preserves any non-ASCII characters in vendor names. This matches the pattern from search_handbook.

### Step 10: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These are the success criteria from the module requirements. Each test verifies a specific requirement or guardrail.
