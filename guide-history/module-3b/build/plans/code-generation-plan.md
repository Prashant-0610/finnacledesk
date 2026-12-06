# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` at the top of guard.py
- [x] Remove the NotImplementedError
- [x] Use `re.findall(r'[Ee]\d{3}', text)` to extract all staff IDs from the message
- [x] Loop through found IDs: if any ID (case-insensitive) doesn't match asker_id, return refusal dict
- [x] Refusal dict: `{"title": "Access to other employee data", "reason": "I can only show you your own claims and information."}`
- [x] If no other employee's ID found, return None

## Step 2: Import dependencies in agent.py
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from typing
- [x] Import `StateGraph, START, END` from langgraph.graph
- [x] Import `ClientSession` (already there)
- [x] Import from model_tools: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

## Step 3: Define AgentState TypedDict
- [x] Create `AgentState` with fields:
  - `conversation: list` (Gemini Content objects)
  - `ai_calls: int`
  - `input_tokens: int`
  - `output_tokens: int`
  - `total_tokens: int`
  - `steps: list` (list of step dicts)
  - `reply: str`
  - `tool_results: list` (list of {"name": str, "data": any})

## Step 4: Implement model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState:`
- [x] Get tools from `await list_tools(session)` (session needs to be in scope)
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Add `result["usage_metadata"]` tokens to state's token counts
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]`: set `state["reply"] = result["text"]`
- [x] Store `result["tool_calls"]` somewhere for tool_step to access (keep in state or as separate variable)
- [x] Return state

## Step 5: Implement tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState:`
- [x] Get the tool_calls from the last model result (need to store them in state)
- [x] Create `calls_and_results = []`
- [x] Loop through each tool call:
  - [x] Try: `result = await call_tool(session, call.name, call.args, asker_id)`
  - [x] Except: catch exception and use it as result
  - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]` if not exception
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] Add `(call, result)` to calls_and_results
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return state

## Step 6: Implement should_continue routing function
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Check if last model result had tool_calls (need to store in state)
- [x] If tool_calls exist and `state["ai_calls"] < MAX_AI_CALLS`: return `"tool_step"`
- [x] Else: return `END`

## Step 7: Build and invoke the graph
- [x] In `answer()` function, create initial state dict with:
  - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - ai_calls: 0, tokens: 0, steps: [], reply: "", tool_results: []
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step)`, `graph.add_node("tool_step", tool_step)`
- [x] Add edges: `graph.add_edge(START, "model_step")`, `graph.add_edge("tool_step", "model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", should_continue)`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results from final_state

## Step 8: Handle session and asker_id scope
- [x] Since model_step and tool_step need session and asker_id, either:
  - Store them in state (add to AgentState), OR
  - Define the step functions inside answer() where session and asker_id are in scope
- [x] Choose option 2 (nested functions) for simpler state

## Step 9: Store tool_calls in state for routing
- [x] Add `last_tool_calls: list` to AgentState
- [x] In model_step, set `state["last_tool_calls"] = result["tool_calls"]`
- [x] In tool_step, read from `state["last_tool_calls"]`
- [x] In should_continue, check `state["last_tool_calls"]`

## Step 10: Time tool calls
- [x] In tool_step, capture `start = time.time()` before each tool call
- [x] Calculate `seconds = round(time.time() - start, 2)` after
- [x] Pass seconds to `tool_step(name, result, seconds)`
