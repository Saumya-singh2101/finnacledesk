# Module 3a: Requirements - Employee Expense Claims Tool

## Goal

Add a secure tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: employees see only their own claims, with the caller's identity determined by the system (never by the AI model).

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns expense claims where `employee_id` matches the asker, sorted by `submitted_on` date newest first.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes, verifying E017 sees only EXP-0033.

### FR2: No model-controlled inputs
The tool accepts zero input parameters. The AI model cannot specify which employee's claims to retrieve.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, verifying the tool's input schema has no properties.

### FR3: System-provided identity
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this; the model never sees it.

**Test:** `uv run tools_check.py --as E012` returns only E012's claims (EXP-0031, EXP-0027).

### FR4: Return structured claim data
Each claim includes 8 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`. Dates are YYYY-MM-DD strings, amounts are numeric values in rupees.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes, confirming all 8 fields exist.

### FR5: Correct sort order
Claims are sorted by `submitted_on` descending (newest first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, verifying E012's claims appear as [EXP-0031, EXP-0027].

### FR6: Empty result for no claims
Employees with no claims (or unknown employee IDs) receive an empty list `[]`, not an error.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes for E999.

## Guardrails

### G1: No cross-employee data access
**What must never happen:** An employee must never see another employee's claims, regardless of how the AI model phrases the request.

**How code enforces it:** 
- The tool has zero input parameters, so the model cannot specify an employee ID
- The asker's identity comes from `ctx.request_context.meta`, which the desk sets and the model never accesses
- The tool filters claims by exact match: `employee_id == asker_id`

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` verifies E017 sees only their own claim, not E012's or others.

### G2: Reject calls without authentication
**What must never happen:** The tool must not return data when no asker is identified.

**How code enforces it:**
- Check `asker_id` at the start of the tool
- If `None` or empty, raise a descriptive error immediately before reading any data
- Error message: "Authentication required"

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, verifying the tool returns an error containing "asker".

### G3: Protect MCP communication channel
**What must never happen:** Debug output must not break the MCP protocol's stdio-based communication.

**How code enforces it:**
- Use `logger.info()` which writes to stderr, not stdout
- Never use `print()` without an explicit `file=sys.stderr` argument
- The MCP server's stdout carries only protocol messages

**Test:** `uv run tools_check.py --as E017` completes successfully, proving the MCP connection works.

## Implementation Scope

**Changes:**
- Add `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`
- Read and parse `data/expense_claims.csv` using Python's standard `csv.DictReader`
- Follow the existing pattern from `search_handbook`: FastMCP decorator, Pydantic input model (empty), context-based asker reading

**No changes:**
- `mcp_runtime.py`, `tests/test_module3a.py`, data files, and other given files remain unchanged
- No new dependencies (use standard library `csv` module)

**Success criteria met when:**
1. All tests in `tests/test_module3a.py` pass
2. `uv run tools_check.py --as E017` lists only EXP-0033
3. `uv run tools_check.py --as E012` lists only EXP-0031 and EXP-0027
4. `uv run check.py` passes every line
