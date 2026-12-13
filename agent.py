"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    tool_calls: list  # from last model call
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str
    asker_id: str
    session: ClientSession


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the conversation and tools."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Append model's response to conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add token counts
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Add step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Save tool calls
    state["tool_calls"] = result["tool_calls"]
    
    # Update reply if model gave text
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tools_node(state: AgentState) -> AgentState:
    """Call each tool the model requested."""
    calls_and_results = []
    
    for call in state["tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        calls_and_results.append((call, result))
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
    
    # Append tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear tool calls
    state["tool_calls"] = []
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or end."""
    if len(state["tool_calls"]) > 0 and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile
    app = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tool_calls": [],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "asker_id": asker_id,
        "session": session,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
