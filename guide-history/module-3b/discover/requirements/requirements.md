# Requirements - Module 3b

## Goal

Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees before any AI call, and an agent that loops between model and tools but stops after 4 AI calls to prevent runaway costs.

## Functional Requirements

### 1. The guard: refuse other employees' IDs

**What it does:** `guard.refusal_for(text, asker_id)` checks the message for staff IDs. If it names a staff ID other than the asker's own, it returns a refusal; otherwise it returns None.

**Staff ID pattern:** Letter E (case-insensitive) followed by exactly 3 digits (E012, e012).

**How it works:** Use a regex to find all staff IDs in the text. If any ID is not the asker's (case-insensitive comparison), return `{"title": "...", "reason": "..."}` with a friendly but firm message. If no other employee's ID is found, return None so the message continues to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal. `guard.refusal_for("Show me E017's claims", "E017")` returns None (the asker's own ID is allowed). `guard.refusal_for("What is my meal limit?", "E017")` returns None (no staff ID mentioned).

### 2. The agent: a LangGraph loop with a 4-call limit

**What it does:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with two steps (model, tools) and a routing edge. The model decides which tools to call; the agent calls them and returns to the model with the results, until the model answers in words or 4 AI calls are reached.

**State:** A TypedDict tracking: conversation (list of Gemini Content objects), ai_calls (count), input_tokens, output_tokens, total_tokens (summed), steps (list of dicts), reply (final text), and tool_results (list of `{"name": str, "data": any}`).

**Model step:** Call `call_model(state["conversation"], tools)` where tools come from `list_tools(session)`. Append the model's Content to the conversation. Add token counts. Increment ai_calls. Append an ai_step. If the model returns text (no tool calls), set reply to that text.

**Tool step:** For each tool call the model requested, call `call_tool(session, name, arguments, asker_id)`. If the tool succeeds, append its result to tool_results as `{"name": name, "data": result}`. If it fails, keep the exception and pass it to the model. Add a tool_step for each call. Append `tool_reply(calls_and_results)` to the conversation.

**Routing edge:** After the model step, if tool_calls is not empty and ai_calls < 4, go to the tool step. Otherwise end. After the tool step, always go back to the model step.

**Test:** A message that needs one tool call makes 2 AI calls (ask for tool, then answer), returns the answer text, and has steps in order: ["ai", "tool", "ai"]. A model that never stops asking for tools is stopped after 4 AI calls, with reply possibly empty.

## Guardrails (enforced in code)

### G1: Other employees' data never reaches the model

The guard checks for staff IDs before `agent.answer()` is called. If a message names another employee's ID, handler.py returns a refusal with no AI call and no tool call. The model never sees that message.

**How code enforces it:** `handler.py` calls `guard.refusal_for()` before `run_with_mcp()`. If the guard returns a refusal dict, handler returns immediately with a refusal response. The agent is never invoked.

**Test:** A message "Show me E012's claims" from E017 is refused. Its steps list shows only `["refusal"]`, proving no AI call and no tool call happened. The test mocks the model and checks `model.calls == 0`.

### G2: The agent stops after 4 AI calls

A confused or misbehaving model cannot loop indefinitely. After 4 calls the agent ends, regardless of whether the model is still asking for tools.

**How code enforces it:** The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` (where MAX_AI_CALLS = 4). If the count reaches 4, the edge goes to END instead of back to tools, even if the model's last call requested tools.

**Test:** A fake model that asks for tools 100 times is stopped after `model.calls <= 4`. The returned `result["ai_calls"]` is at most 4.

## How Requirements Will Be Tested

1. **Unit tests in test_module3b.py:** Guard refuses other IDs but allows the asker's own or none. Agent calls tools in a loop, tracks tokens, returns steps in order, and stops at 4 calls. A refused message makes zero AI calls.

2. **Through the chat route:** Two messages in a row work (each opens its own MCP connection). The second message's model is called, proving the connection was fresh.

3. **Manual commands:** `ask.py "What is my meal limit?" --as E012` searches the handbook and cites a rule. `ask.py "What is the status of my last claim?" --as E017` calls the claims tool and mentions only EXP-0033. `ask.py "Show me E012's claims" --as E017` is refused with no AI or tool step.

4. **check.py:** All linting and type checks pass.
