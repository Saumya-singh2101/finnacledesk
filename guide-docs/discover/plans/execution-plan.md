# Module 3a: Execution Plan

## Files to change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server where all tools live. The module prompt specifies adding the tool here, following the pattern of `search_handbook`.

**What gets added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- A helper function to read and parse `data/expense_claims.csv`
- The tool function decorated with `@mcp.tool()`
- Logic to read asker_id from context, filter claims, sort newest first, and return as JSON

## Tests to run

The locked test file `tests/test_module3a.py` already exists with all necessary tests:

1. **Tool exists:** Verifies the MCP server exposes `get_my_expense_claims`
2. **Employee sees only own claims:** E017 sees only EXP-0033
3. **Claims sorted newest first:** E012's claims appear as [EXP-0031, EXP-0027]
4. **Correct fields:** Each claim has all 8 required fields
5. **No inputs allowed:** Tool input schema has no properties
6. **No asker rejected:** Call without asker_id fails with descriptive error
7. **Unknown employee:** E999 gets empty list

Additionally, manual verification through:
- `uv run tools_check.py --as E017` → should list only EXP-0033
- `uv run tools_check.py --as E012` → should list EXP-0031 and EXP-0027
- `uv run check.py` → all system checks pass

## What will NOT be done

**No changes to:**
- `mcp_runtime.py` (already handles passing asker_id in meta)
- `handler.py` (module 3b will add the agent that calls this tool)
- `tests/test_module3a.py` (locked test file)
- Data files (given as-is)
- Any other existing files

**No new dependencies:**
- Use standard library `csv` module for parsing
- `mcp` stays at pinned version 1.30.0

**No chat page integration yet:**
- Module 3b will build the agent
- This module only verifies through `tools_check.py` and pytest

## Work estimate

One unit of work: Add one tool function with supporting code to `server.py` (approximately 60-80 lines of code).
