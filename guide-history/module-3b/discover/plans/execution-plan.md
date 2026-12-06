# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What changes:** Fill in the `refusal_for(text, asker_id)` function.

**What it does:** Use a regular expression to find all staff IDs in the text (pattern: E or e, followed by digits). If any ID found is not the asker's own ID (case-insensitive comparison), return `{"title": "...", "reason": "..."}` with a plain-English explanation. Otherwise return None.

**Why here:** This is the guard that blocks questions about other employees before any AI call.

### 2. `agent.py`
**What changes:** Fill in the `answer(session, text, asker_id)` function.

**What it does:** Build a LangGraph StateGraph with:
- **State**: TypedDict with conversation (list of Gemini Content objects), steps (list of dicts), ai_calls (int), input_tokens, output_tokens, total_tokens (ints), tool_results (list of dicts)
- **model_step node**: Call list_tools() once to get the tools list. Call call_model(state["conversation"], tools). Append the model's Content to conversation. If the model gave text, save it. Add an ai_step(). Increment counters.
- **tool_step node**: For each tool the model requested, call call_tool(), collect the result or error, add a tool_step(). Build a tool_reply() message and append it to conversation.
- **route_after_model edge**: If ai_calls >= MAX_AI_CALLS, go to END. If the model asked for tools, go to "tools". Otherwise END.
- **route_after_tools edge**: Always return "model" (go back to the model with the tool results).
- **Initial state**: conversation starts with the user's message as `[types.Content(role="user", parts=[types.Part(text=text)])]`, everything else empty or zero.
- **Return**: Extract reply, steps, counters, tool_results from the final state and return as a dict.

**Why here:** This is the agentic loop: model decides, tools execute, model answers.

## Tests to Write

No new tests. The locked test file `tests/test_module3b.py` has all the tests:
- Guard refuses other IDs, allows own ID or no ID
- Guard blocks a message before any AI call
- Agent calls a tool then answers
- Agent stops after 4 AI calls
- Steps are in order
- Tokens are summed
- Two messages in a row through the chat route (each with its own MCP session)

## What We Will Not Do

- Change handler.py, model_tools.py, mcp_runtime.py or tests/test_module3b.py (they are given and locked)
- Add conversation memory (out of scope for this module)
- Add a YAML allow-list or questions back to the user (mentioned as full-build features only)
- Build extra test files (the locked tests are sufficient)

## Order of Work

1. **guard.py**: Implement refusal_for() with regex matching and ID comparison
2. **agent.py**: Define the State TypedDict
3. **agent.py**: Implement model_step() node
4. **agent.py**: Implement tool_step() node
5. **agent.py**: Implement route_after_model() edge
6. **agent.py**: Implement route_after_tools() edge (trivial: always "model")
7. **agent.py**: Build the StateGraph, compile it, run it with initial state, return the result
8. Run tests and verify success criteria
