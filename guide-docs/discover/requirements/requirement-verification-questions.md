# Requirements Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When checking for other employees' IDs, should the guard match only the exact pattern E followed by digits (E012, e012), or should it also catch variations like "E 012" (with space) or "E-012" (with hyphen)?

**Options:**
A. Match only E followed by digits directly (E012, e012), case-insensitive  
B. Match variations with spaces or hyphens too (E 012, E-012)  
C. Match any E followed by numbers anywhere in the text  
D. Other (please describe)

**Recommended:** A - The tests show exact patterns like E012 and e012, and the existing employees.csv likely uses the tight format. Matching variations adds complexity without clear value.

[Answer]: A How strict is the staff ID pattern? answer: "The letter E, in capitals or not, followed by three or four digits, as a whole word.

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (for example "Compare E012's claims with E017's claims"), what should the guard do?

**Options:**
A. Refuse if ANY staff ID mentioned is not the asker's  
B. Refuse only if ALL staff IDs are different from the asker's  
C. Count the asker's own ID as allowed, refuse only if other IDs appear  
D. Other (please describe)

**Recommended:** C - The goal is to block questions about other employees. If the message says "Show me E012's claims and E017's claims" from E017, it still asks about E012, so refuse.

[Answer]: C

---

## Question 3: Agent loop stopping condition
The agent must stop after at most 4 AI calls. Should it also stop if:
- The model gives a final text answer (not asking for more tools)
- The model asks for a tool but we've already done 3 AI calls (so calling the model again would be the 5th)

**Options:**
A. Stop after 4 AI calls regardless of whether the model gave an answer  
B. Stop when the model gives a text answer, OR after 4 AI calls, whichever comes first  
C. Stop before the tool step if doing that tool call would push us past 4 AI calls  
D. Other (please describe)

**Recommended:** B - The tests show the normal case (1 tool turn = 2 AI calls: request tool, then answer), and the loop case (100 tool turns caps at 4 AI calls). The agent should stop when it gets an answer OR hits the limit.

[Answer]: B

---

## Question 4: Agent state structure
What fields should the agent's state TypedDict hold? The return dict needs reply, steps, ai_calls, tokens and tool_results.

**Options:**
A. State holds: conversation (list of Contents), steps, ai_calls, tokens, tool_results, tools_list  
B. State holds: conversation, steps, counters (ai_calls, tokens), tool_results, session, text, asker_id, tools_list  
C. State holds only what changes: conversation, steps, ai_calls, input/output/total tokens, tool_results  
D. Other (please describe)

**Recommended:** A - The conversation grows with each model/tool turn. Steps, counters and tool_results accumulate. The session, text, asker_id and tools_list stay constant, so they can be in the closure rather than state.

[Answer]:B, Everything answer() must return is built up step by step, so nothing is lost or out of order.
---

## Question 5: Tool call error handling
If a tool call fails (for example the MCP server returns an error), should the agent:

**Options:**
A. Pass the error back to the model as a tool result, let it decide what to say  
B. Stop immediately and return an error reply  
C. Skip that tool and continue with other tools the model requested  
D. Other (please describe)

**Recommended:** A - The given `tool_step()` already handles errors by showing "Called X (failed)" and the error text. Passing it to the model as a tool response lets the model explain or try something else.

[Answer]: A

---

## Question 6: Steps order and detail
The tests check that steps are in the order they happened: each AI call and each tool call. Should we also include any other step types?

**Options:**
A. Only "ai" and "tool" (or "search" for search_handbook) steps  
B. Include a "refusal" step if the guard blocks the message  
C. Include a "limit" step if the agent stops at MAX_AI_CALLS without an answer  
D. Other (please describe)

**Recommended:** A for the agent (B is already in handler.py). The agent returns steps from its own work. If it hits the limit, the last step is the 4th AI call; the reply will be empty, which the handler turns into FINANCE_TEAM_REPLY.

[Answer]: A

---

## Assumptions

1. **Staff ID format**: The employees.csv file uses the pattern E followed by exactly 3 digits (E012, E017). The guard checks case-insensitively because people type in lower case too.

2. **LangGraph version**: We use langgraph 1.2.16 as pinned. The API for StateGraph, nodes, edges and conditional routing is stable in 1.2.x.

3. **Given helpers are correct**: model_tools.py's call_model, call_tool, tool_reply, ai_step and tool_step work as documented. We call them and don't reimplement their logic.

4. **MCP session management**: mcp_runtime.py handles the session lifecycle. The agent receives the session and uses it; it doesn't open or close connections.

5. **One message, one agent run**: Each call to agent.answer() is independent. No conversation memory persists between messages in this module (the prompt says memory is in the full build only).

6. **Gemini's Content objects are opaque**: We append the Content that call_model returns to the conversation list unchanged, as the docstring says. We don't construct Content objects ourselves except for the initial user message.

7. **Test constraints are the full spec**: If the tests pass and the success criteria are met, the implementation is correct. Edge cases not covered by tests (like a message with 10 tool calls, or a tool that returns invalid JSON) are out of scope.
