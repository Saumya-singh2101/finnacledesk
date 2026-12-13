# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`. Use a regex to find staff IDs matching `\bE\d{3,4}\b` (case-insensitive, whole word). If any ID found is not the asker_id (case-insensitive comparison), return `{"title": "...", "reason": "..."}` in plain words. Otherwise return None.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`. Build a LangGraph StateGraph with:
- A TypedDict state holding: conversation (list of Content objects), tool_calls (list from last model call), ai_calls (int), steps (list of dicts), tool_results (list of dicts), input_tokens (int), output_tokens (int), total_tokens (int), reply (str), asker_id (str), session (ClientSession)
- A model step that calls `call_model(state["conversation"], tools)`, appends the model's Content to conversation, increments ai_calls, adds token counts, appends an ai_step, saves tool_calls, and updates reply if the model gave text
- A tool step that calls each tool in tool_calls using `call_tool(session, name, args, asker_id)`, collects results, appends tool_step for each, saves tool_results, appends the tool_reply() to conversation, and clears tool_calls
- A conditional edge after the model step: if tool_calls is not empty and ai_calls < MAX_AI_CALLS, route to tool step; otherwise END
- An unconditional edge from tool step back to model step
- Start with the model step, initial conversation has the user's message

The graph runs with `graph.compile().invoke(initial_state)` and returns the final state as a dict.

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already has all the tests.

## What Will Not Be Done

- No changes to `handler.py`, `model_tools.py`, `mcp_runtime.py`, `main.py` or any test file
- No conversation memory (keeping earlier messages in the conversation)
- No questions back to the user (the agent answers from tools only)
- No YAML allow-list of safe topics
- No extra test file (all tests are in the locked file)
