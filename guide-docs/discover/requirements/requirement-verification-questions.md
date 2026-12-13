# Module 3b: Requirements Questions

Please answer each question below by marking your choice.

---

## Question 1: Staff ID pattern matching

The guard must refuse messages naming another employee's ID. Staff IDs look like E012. How strict should the pattern be?

A. Match only the exact format `E` followed by three digits (E012), case-insensitive  
B. Match `E` followed by any number of digits (E1, E12, E012, E0123)  
C. Match variations like "employee 012" or "staff E012"  
D. Other (please describe)

**Recommended: A** — The test shows E012 and e012, and the data shows three-digit IDs only. Matching more patterns risks false positives (like "E1" in "SCHEDULE1").

[Answer]: D 
Match E followed by three or four digits, case-insensitive, as a whole word (\bE\d{3,4}\b) 

---

## Question 2: What if the message names multiple staff IDs, including the asker's own?

For example, E017 asks "Compare my claims to E012's claims".

A. Refuse: the message names another employee's ID, even though it also names the asker's  
B. Allow: the asker's own ID is present, so it's not purely about another employee  
C. Other (please describe)

**Recommended: A** — The guardrail is that another employee's ID triggers refusal. The asker's presence doesn't override that.

[Answer]: A

---

## Question 3: Agent reply when it stops at the MAX_AI_CALLS limit

If the model keeps asking for tools and the agent stops after 4 AI calls without getting a text answer, what should the reply be?

A. Empty string "" (as the task says)  
B. The fallback message "I couldn't answer that here. Please contact the Finance team."  
C. Other (please describe)

**Recommended: A** — The task says `reply: the model's final text ("" if it stopped at the limit without one)`. The handler already turns an empty reply into the fallback message.

[Answer]: A

---

## Question 4: LangGraph state structure

What fields should the agent's state TypedDict hold?

A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), input_tokens (int), output_tokens (int), total_tokens (int), reply (str)  
B. Only conversation and ai_calls; compute the rest at the end  
C. Other (please describe)

**Recommended: A** — The steps, tokens and tool_results must accumulate through the loop. Computing them at the end would require re-parsing the conversation.

[Answer]: A

---

## Assumptions

1. The guard uses a regex to find staff IDs in the format `E\d{3}` (case-insensitive).
2. The agent uses LangGraph 1.2.16's `StateGraph` with `add_node`, `add_edge` and `add_conditional_edges`.
3. The routing edge checks `len(state["tool_calls"]) > 0 and state["ai_calls"] < MAX_AI_CALLS` to decide whether to call tools or end.
4. Each step appends to `state["steps"]` so they stay in order.
5. The agent returns the final state as a dict, with the fields the handler expects.
