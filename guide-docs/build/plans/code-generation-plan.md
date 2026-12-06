# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regular expressions
- [x] Define regex pattern to match staff IDs: `\bE\d{3,4}\b` (word boundary, E, 3 or 4 digits, word boundary), case-insensitive
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Compare each found ID to asker_id (case-insensitive)
- [x] If any ID is not the asker's, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] Otherwise return `None`

## Step 2: Import required modules in agent.py
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing` for state type
- [x] Import `StateGraph` and `END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `ClientSession` from `mcp` (already imported)
- [x] Import helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 3: Define the State TypedDict
- [x] Create `class State(TypedDict):` with fields:
  - `conversation`: list (holds Content objects)
  - `steps`: list (holds step dicts)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list (holds {"name": str, "data": any} dicts)

## Step 4: Implement model_step() function
- [x] Accept `state: State` parameter, return `State`
- [x] Call `call_model(state["conversation"], tools)` where tools is from closure
- [x] Get the result dict with content, text, tool_calls, usage_metadata, seconds
- [x] Append result["content"] to state["conversation"]
- [x] If result["text"] is not empty, store it (we'll save reply in closure or state)
- [x] Create ai_step dict: `ai_step(state["ai_calls"] + 1, result)`
- [x] Append the ai_step dict to state["steps"]
- [x] Increment state["ai_calls"] by 1
- [x] Add usage_metadata tokens to state["input_tokens"], state["output_tokens"], state["total_tokens"]
- [x] Return updated state

## Step 5: Implement tool_step() function
- [x] Accept `state: State` parameter, return `State`
- [x] Get the last message in conversation (it's the model's Content with tool calls)
- [x] Extract tool_calls from that Content's parts
- [x] For each tool call:
  - Start timer
  - Call `call_tool(session, call.name, call.args, asker_id)` (session and asker_id from closure)
  - Catch exceptions and store as result
  - Stop timer
  - Create tool_step dict: `tool_step(call.name, result, seconds)`
  - Append to state["steps"]
  - If result is not an exception, append `{"name": call.name, "data": result}` to state["tool_results"]
  - Build calls_and_results list: `[(call, result)]`
- [x] Create tool_reply message: `tool_reply(calls_and_results)`
- [x] Append tool_reply to state["conversation"]
- [x] Return updated state

## Step 6: Implement route_after_model() function
- [x] Accept `state: State` parameter, return `str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get the last message in conversation (the model's last Content)
- [x] Check if any parts have function_call
- [x] If yes, return `"tools"` (the name of the tool_step node)
- [x] Otherwise return `END`

## Step 7: Implement route_after_tools() function
- [x] Accept `state: State` parameter, return `str`
- [x] Always return `"model"` (go back to model_step)

## Step 8: Build and run the StateGraph in answer() function
- [x] Make answer() an `async def` (LangGraph nodes are async)
- [x] Call `await list_tools(session)` to get tools list (keep in closure)
- [x] Create StateGraph: `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from "model": `graph.add_conditional_edges("model", route_after_model)`
- [x] Add conditional edge from "tools": `graph.add_conditional_edges("tools", route_after_tools)`
- [x] Compile: `app = graph.compile()`
- [x] Create initial state with user message: `initial = {"conversation": [types.Content(role="user", parts=[types.Part(text=text)])], "steps": [], "ai_calls": 0, ...}`
- [x] Run: `final_state = await app.ainvoke(initial)`
- [x] Extract reply from final conversation (last model message's text, or "" if none)
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results from final_state

## Step 9: Handle the reply extraction
- [x] After graph finishes, iterate backward through final_state["conversation"]
- [x] Find the first Content with role="model" that has text in its parts
- [x] Extract and join the text from parts (excluding thought parts)
- [x] If no text found, reply is ""
