# Module 3b: Requirements

## Goal

Add a guard and an AI agent to FinnacleDesk. The guard refuses messages about other employees' data before any AI call. The agent loops between asking the AI model which tool to call and calling that tool, until the model gives a text answer or the loop reaches a safety limit.

## Functional Requirements

### FR1: Guard refuses messages naming another employee's staff ID

The guard checks the message text before any AI call. If the text contains a staff ID (E012 or e012, matching the pattern `\bE\d{3,4}\b` as a whole word) that is not the asker's own ID, the guard returns a refusal with a title and a reason in plain words. Otherwise it returns None and the message continues to the agent.

**How tested:** The locked test `test_the_guard_refuses_another_employees_id` passes messages with E012, e012 and E013 to the guard when the asker is E017. Each returns a refusal dict. The test `test_the_guard_lets_through_no_id_or_the_askers_own` passes messages with no ID or E017 (the asker's own) and expects None.

### FR2: Refused messages make no AI call and no tool call

A refused message returns a response with the refusal and one step of kind "refusal". The AI model is never called, and no tool is called.

**How tested:** The locked test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" from E017 through the full handler. The fake model's call count is 0, and the response steps show only one step of kind "refusal".

### FR3: Agent loops between model and tool steps

The agent uses a LangGraph StateGraph with a model step (a node that calls the AI model with the conversation and tools), a tool step (a node that calls each tool the model asked for), and a conditional edge that routes to the tool step if the model asked for tools and fewer than MAX_AI_CALLS have been made, or ends otherwise. After the tool step, an edge goes back to the model step.

**How tested:** The locked test `test_the_agent_calls_the_tool_then_answers` runs the agent with a fake model that asks for `get_my_expense_claims` once, then answers in text. The result shows 2 AI calls (one asking for the tool, one answering) and the tool's data.

### FR4: Agent stops after at most 4 AI calls

If the model keeps asking for tools, the agent stops after MAX_AI_CALLS (which is 4). The reply is an empty string if the model gave no text answer yet. The handler turns that into the fallback message.

**How tested:** The locked test `test_the_agent_stops_after_four_ai_calls` runs the agent with a fake model that never stops asking for tools. The model's call count is at most 4, and the result's ai_calls is at most 4.

### FR5: Steps are in the order they happened

The agent's returned steps list shows each AI call and each tool call in the order they happened: ai, tool, ai for one tool call; ai, tool, ai, tool, ai for two; and so on.

**How tested:** The locked test `test_the_steps_are_in_the_order_they_happened` runs the agent with one tool call and checks that the steps are `["ai", "tool", "ai"]`.

### FR6: Token counts are summed over all AI calls

The agent returns input_tokens, output_tokens and total_tokens, summed from each AI call's usage_metadata.

**How tested:** The locked test `test_the_tokens_are_added_up` runs the agent with 2 AI calls (each call returns 100 input, 20 output, 120 total in the fake model) and checks the result is (200, 40, 240).

### FR7: The agent works through the chat page's route

Two messages in a row can be sent through the FastAPI route `/api/chat`, which calls the handler, which calls the agent. Each message gets its own MCP connection.

**How tested:** The locked test `test_two_messages_in_a_row_through_the_chat_page` sends the same message twice and checks both get a reply mentioning EXP-0033.

## Guardrails

**Guardrail 1: Another employee's data is refused in code, before any AI call.** The guard uses a regex to find staff IDs in the message. If any ID is not the asker's, the message is refused. The AI model never sees that message, so it cannot be talked out of the rule by a cleverly worded prompt. This is enforced by `guard.refusal_for()` running before `agent.answer()` in `handler.py`.

**Guardrail 2: A confused model cannot loop and spend money.** If the model keeps asking for tools, the agent stops after 4 AI calls. This is enforced by the conditional edge checking `state["ai_calls"] < MAX_AI_CALLS` before allowing another model call.

## What will not be built

Conversation memory (keeping earlier messages), questions back to the user, and a YAML allow-list of safe topics are in the full build that the facilitator shows. They are not part of this module.
