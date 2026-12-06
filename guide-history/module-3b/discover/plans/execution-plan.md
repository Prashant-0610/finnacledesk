# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.

**How:** Use `re.findall()` with pattern `r'[Ee]\d{3}'` to find all staff IDs in the text. Loop through them: if any ID doesn't match the asker_id (case-insensitive), return `{"title": "Access to other employee data", "reason": "I can only show you your own claims and information."}`. If all IDs are the asker's, or none are found, return None.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)`.

**How:** 
- Define a TypedDict `AgentState` with fields: conversation (list), ai_calls (int), input_tokens, output_tokens, total_tokens (all int), steps (list), reply (str), tool_results (list).
- Create a `StateGraph[AgentState]`.
- Add two nodes: `model_step` (async function) and `tool_step` (async function).
- `model_step`: Get tools from `list_tools(session)`, call `call_model(state["conversation"], tools)`, append the result's Content to conversation, add tokens, increment ai_calls, append `ai_step()`, set reply if text is present.
- `tool_step`: Loop through tool_calls from the last model result, call each with `call_tool(session, name, args, asker_id)`, catching exceptions. Append tool_results and tool_step for each. Build a tool_reply() and append it to conversation.
- Add edges: `START -> model_step`, `model_step -> should_continue` (conditional), `tool_step -> model_step`.
- `should_continue`: Returns `"tool_step"` if the model asked for tools and ai_calls < 4, else `END`.
- Compile the graph and invoke it with initial state.

## Tests to Write

No new test files. The locked `tests/test_module3b.py` already covers:
- Guard refuses other IDs, allows asker's own or none
- Agent calls model, then tool, then model again
- Steps are in order
- Tokens sum correctly
- Agent stops at 4 calls
- Two messages through the chat route work (fresh MCP connection each time)

## What We Will Not Do

- **No conversation memory:** Each message starts fresh. The full build adds memory; this module doesn't.
- **No questions back to the user:** The agent answers from tools only. Asking clarifying questions is in the full build.
- **No YAML allow-list:** The full build filters which tools the agent can use. Here the agent sees all tools the MCP server offers.
- **No retry logic for tools:** If a tool fails, the error goes to the model once. The model can try again if it wants, but no automatic retry in the tool_step.
- **No streaming:** The agent returns the complete answer. Streaming is a later enhancement.

## Order of Work

1. Write `guard.refusal_for()` in `guard.py`
2. Write the TypedDict and graph structure in `agent.py`
3. Write `model_step` function
4. Write `tool_step` function
5. Write `should_continue` routing function
6. Wire the graph and invoke it
7. Run all tests and verify success criteria
