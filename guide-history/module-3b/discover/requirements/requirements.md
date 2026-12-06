# Requirements: Module 3b - Guard and Agent

## Goal

Add an agentic loop to FinnacleDesk: the AI model decides which tools to call, the desk calls them, and the model answers from the results. Two guardrails, enforced in code, protect against misuse and runaway costs.

## Functional Requirements

### FR1: Guard blocks questions about other employees' claims
**What:** If a message contains a staff ID (pattern: E followed by digits, case-insensitive) that is not the asker's own ID, refuse it before making any AI call or tool call.

**Why:** An employee must not see another employee's expense claims. A prompt can be talked around; code cannot.

**How tested:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal, with steps showing no AI call and no tool call. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model was never called.

### FR2: Guard allows the asker's own ID and messages with no ID
**What:** Messages that mention no staff ID, or only the asker's own ID, pass through the guard.

**Why:** An employee asking about their own claims is allowed. "What is my meal limit?" has no ID and is a valid question.

**How tested:** `test_the_guard_lets_through_no_id_or_the_askers_own` confirms that "What is the status of my last claim?" and "Show me E017's claims" from E017 both return None (no refusal).

### FR3: Agent loops between model and tools
**What:** The agent runs a LangGraph StateGraph with two nodes (model step, tool step) and a routing edge. After the model step, if the model requested tools and the AI call limit has not been reached, the edge routes to the tool step. After the tool step, the edge routes back to the model. When the model gives a text answer or the limit is reached, the edge routes to END.

**Why:** This is an agentic loop: the model decides what to do next, based on what the tools returned.

**How tested:** `test_the_agent_calls_the_tool_then_answers` confirms the agent calls get_my_expense_claims and then answers, with ai_calls=2.

### FR4: Agent stops after 4 AI calls
**What:** The agent never makes more than 4 calls to the AI model for one message, even if the model keeps asking for tools.

**Why:** A confused or misbehaving model must not loop indefinitely and spend money.

**How tested:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that asks for tools 100 times. The result shows ai_calls ≤ 4, and the test confirms `model.calls <= agent.MAX_AI_CALLS == 4`.

### FR5: Steps are returned in order
**What:** The agent returns a list of steps (each with kind, title, detail, seconds, tokens) in the order they happened: AI call 1, tool call, AI call 2, etc.

**Why:** The chat page shows "What I did" in a timeline. Steps out of order confuse the employee.

**How tested:** `test_the_steps_are_in_the_order_they_happened` checks that the kinds list is `["ai", "tool", "ai"]` for a one-tool interaction.

### FR6: Token counts are summed
**What:** The agent returns input_tokens, output_tokens, total_tokens, summed over all AI calls in the conversation.

**Why:** The desk shows token usage to the employee and logs it for cost tracking.

**How tested:** `test_the_tokens_are_added_up` confirms that two AI calls (100 input + 20 output each) result in (200, 40, 240).

## Guardrails (enforced in code)

### GR1: No other employee's data leaves the guard
A message naming another employee's staff ID is refused in `guard.refusal_for()` and never reaches `agent.answer()`. The refusal step is added by handler.py; the agent never runs.

**Code enforcement:** `guard.refusal_for(text, asker_id)` uses a regular expression to find all staff IDs in the text (case-insensitive), and returns a refusal dict if any ID other than asker_id is found. handler.py checks this result before calling the agent.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms model.calls == 0.

### GR2: The agent stops after 4 AI calls
The agent counts AI calls and stops routing to the model step once ai_calls reaches MAX_AI_CALLS (4).

**Code enforcement:** The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and routes to END if true, otherwise checks if the model asked for tools.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives a model that never stops asking, confirms agent.MAX_AI_CALLS == 4 and result["ai_calls"] <= 4.

## Non-Functional Requirements

### NFR1: Use LangGraph as the orchestration framework
The agent is built with langgraph 1.2.16's StateGraph, with typed state, nodes and edges.

### NFR2: Use the given helpers
The agent calls list_tools(), call_model(), call_tool(), tool_reply(), ai_step() and tool_step() from model_tools.py. It does not reimplement their logic or construct Gemini Content objects directly.

### NFR3: Keep state changes in nodes
LangGraph ignores state changes made in an edge function. All state updates (appending to conversation, steps, incrementing counters) happen inside the model_step and tool_step nodes.

## Out of Scope

- Conversation memory across messages (mentioned in the prompt as "in the full build")
- Asking clarifying questions back to the employee
- An allow-list of which tools an employee may use
- Handling images or attachments in messages
- Retrying failed tool calls
- Detailed logging of tool arguments (the step shows the tool name and result count only)
