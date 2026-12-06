"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state that grows through the conversation."""
    conversation: list  # List of types.Content objects
    steps: list  # List of step dicts for "What I did"
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list  # List of {"name": str, "data": any}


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
    # Get the tools list once at the start
    tools = await list_tools(session)
    
    # Define the model step (node)
    async def model_step(state: State) -> State:
        """Call the AI model with the current conversation."""
        result = await call_model(state["conversation"], tools)
        
        # Append the model's Content to the conversation
        state["conversation"].append(result["content"])
        
        # Add the AI step
        state["steps"].append(ai_step(state["ai_calls"] + 1, result))
        
        # Increment counters
        state["ai_calls"] += 1
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        return state
    
    # Define the tool step (node)
    async def tool_step_node(state: State) -> State:
        """Call the tools the model requested."""
        # Get the last message (the model's Content with tool calls)
        last_content = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            # Add the tool step
            state["steps"].append(tool_step(call.name, result, seconds))
            
            # Add to tool_results if successful
            if not isinstance(result, Exception):
                state["tool_results"].append({"name": call.name, "data": result})
            
            calls_and_results.append((call, result))
        
        # Create the tool reply message and append to conversation
        reply_content = tool_reply(calls_and_results)
        state["conversation"].append(reply_content)
        
        return state
    
    # Define the routing edge after model
    def route_after_model(state: State) -> str:
        """Route to tools if model asked for them and we haven't hit the limit, otherwise END."""
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts if part.function_call)
        
        if has_tool_calls:
            return "tools"
        return END
    
    # Define the routing edge after tools
    def route_after_tools(state: State) -> str:
        """Always go back to the model after calling tools."""
        return "model"
    
    # Build the StateGraph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model)
    graph.add_conditional_edges("tools", route_after_tools)
    
    # Compile and run
    app = graph.compile()
    
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply from the final conversation
    reply = ""
    for content in reversed(final_state["conversation"]):
        if content.role == "model":
            # Join text parts, excluding thought parts
            text_parts = [part.text for part in content.parts if part.text and not getattr(part, "thought", False)]
            if text_parts:
                reply = "".join(text_parts).strip()
                break
    
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

