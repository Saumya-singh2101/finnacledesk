# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of `guard.py`
- [x] Define regex pattern `r'\bE\d{3,4}\b'` with `re.IGNORECASE` flag
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Convert asker_id to uppercase for comparison
- [x] Check if any found ID (uppercased) is not equal to the asker's ID
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims and data."}`
- [x] Otherwise return `None`

## Step 2: Implement agent.answer() - Define state TypedDict
- [x] Import `TypedDict`, `Annotated` from `typing`
- [x] Import `operator` for the reducer
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import `ClientSession` from `mcp`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState(TypedDict)` with fields:
  - `conversation`: `list[types.Content]`
  - `tool_calls`: `list` (from last model call)
  - `ai_calls`: `int`
  - `steps`: `list[dict]`
  - `tool_results`: `list[dict]`
  - `input_tokens`: `int`
  - `output_tokens`: `int`
  - `total_tokens`: `int`
  - `reply`: `str`
  - `asker_id`: `str`
  - `session`: `ClientSession`

## Step 3: Implement the model step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `await list_tools(state["session"])` to get available tools
- [x] Call `await call_model(state["conversation"], tools)`
- [x] Append the returned `content` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add the usage_metadata tokens to state's token counts
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Save `result["tool_calls"]` to `state["tool_calls"]`
- [x] If `result["text"]` is not empty, set `state["reply"]` to it
- [x] Return the modified state

## Step 4: Implement the tool step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Create empty list `calls_and_results = []`
- [x] For each `call` in `state["tool_calls"]`:
  - [x] Try calling `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - [x] Catch exceptions and store the exception object as the result
  - [x] Record start time before call, calculate seconds after
  - [x] Append `(call, result)` to `calls_and_results`
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] If result is not an exception, append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Clear `state["tool_calls"]` to empty list
- [x] Return the modified state

## Step 5: Implement the routing edge function
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] If `len(state["tool_calls"]) > 0 and state["ai_calls"] < MAX_AI_CALLS`, return `"tools"`
- [x] Otherwise return `END`

## Step 6: Build and compile the graph
- [x] In `answer()`, create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Add edge from START to "model": `graph.add_edge(START, "model")`
- [x] Add conditional edge from "model": `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge from "tools" back to "model": `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 7: Initialize state and run the graph
- [x] Create `initial_state` dict with:
  - `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - `tool_calls`: `[]`
  - `ai_calls`: `0`
  - `steps`: `[]`
  - `tool_results`: `[]`
  - `input_tokens`: `0`
  - `output_tokens`: `0`
  - `total_tokens`: `0`
  - `reply`: `""`
  - `asker_id`: `asker_id`
  - `session`: `session`
- [x] Call `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` from `final_state`
