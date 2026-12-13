# Module 3a: Requirement Verification Questions

## Question 1: Error message when asker is missing
When a tool call has no `asker_id` in the request's `_meta`, what should the error message say?

A) "Missing asker_id in request metadata"
B) "No asker provided"
C) "Authentication required" (recommended)
D) Other (please describe)

**Why this matters:** The error message guides debugging when the tool is called incorrectly. A clear message helps developers understand what went wrong.

**Recommended:** C - "Authentication required" is security-focused and clear for a finance system.

[Answer]:

---

## Question 2: Logging detail level
What information should the tool log when called successfully?

A) Just the asker_id (for example "get_my_expense_claims called by E017")
B) The asker_id and the number of claims returned
C) The asker_id and all claim IDs returned
D) Other (please describe)

**Why this matters:** Logs help debug issues and audit access to private data, but too much detail clutters the logs.

**Recommended:** A - Matches the existing `search_handbook` pattern and provides enough context for auditing without clutter.

[Answer]:

---

## Question 3: Empty result for unknown employees
When an employee_id exists in `employees.csv` but has no claims in `expense_claims.csv`, should the tool:

A) Return an empty list `[]` (recommended)
B) Return a message "No claims found for this employee"
C) Raise an error
D) Other (please describe)

**Why this matters:** The test expects `[]` for E999 (unknown), and consistency matters for the AI model's interpretation.

**Recommended:** A - Returns `[]` for both unknown employees and known employees with no claims. Keeps the interface simple and consistent.

[Answer]:

---

## Question 4: Date and amount formats in the tool's description
The tool's docstring must describe the data format for the AI model. Should it say:

A) "dates as YYYY-MM-DD, amounts in rupees as integers"
B) "dates as YYYY-MM-DD strings, amounts in rupees as numeric values" (recommended)
C) "ISO date format and numeric amounts in INR"
D) Other (please describe)

**Why this matters:** The model uses this description to understand and explain the data to users. Clear format information reduces confusion.

**Recommended:** B - Matches the prompt's requirements and is clearest for the model.

[Answer]:

---

## Question 5: CSV reading approach
How should the tool read `data/expense_claims.csv`?

A) Python's `csv` module with `DictReader`
B) `pandas.read_csv()` (requires adding pandas dependency)
C) Read as text and parse manually (recommended)
D) Other (please describe)

**Why this matters:** The project already has no pandas dependency. Adding it for one small CSV adds weight.

**Recommended:** A - Standard library approach, matches the small file size and simple structure.

[Answer]:

---

## Question 6: Field name handling from CSV
The CSV header has fields like `claim_id`, `expense_date`. Should the tool:

A) Return them exactly as they appear in CSV (for example `claim_id`, `expense_date`) (recommended)
B) Convert to camelCase (for example `claimId`, `expenseDate`)
C) Convert to different names for clarity
D) Other (please describe)

**Why this matters:** The test expects fields like `claim_id` and `expense_date`, so we must match that.

**Recommended:** A - Matches test expectations and keeps data layer consistent with CSV structure.

[Answer]:

---

## Assumptions

Based on the given files, tests, and module prompt, I am making these assumptions:

1. **Sort order**: "Newest first" means sorted by `submitted_on` date descending (the test for E012 expects EXP-0031 before EXP-0027, and 2026-12-02 is after 2026-11-21).

2. **Eight fields returned**: The tool returns these 8 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`. The CSV also has `decided_by`, but the test doesn't check for it, so I'll omit it.

3. **File path**: The CSV is at `data/expense_claims.csv` relative to the project root (where `server.py` runs).

4. **No validation of employee existence**: If the asker_id doesn't exist in `employees.csv`, the tool still works - it just returns an empty list.

5. **Amount field stays as-is**: The CSV has integer amounts (650, 900, etc.); they are returned as integers, not formatted with currency symbols.

6. **Status values preserved**: The `status` field has values like "approved" or "pending", returned exactly as they appear in the CSV.

Do these assumptions match your understanding?
