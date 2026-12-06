# Requirement Verification Questions - Module 3b

## 1. Staff ID pattern matching

The guard must catch staff IDs in various forms (E012, e012). Should it also catch partial patterns like "E12" (missing leading zero) or "employee 012"?

**Options:**
A. Match only the exact format: letter E (case-insensitive) followed by exactly 3 digits  
B. Also match variations like "E12", "employee 012", "staff 012"  
C. Match any letter followed by 2-4 digits (more permissive)  
D. Other (please describe)

**Recommended:** A — The tests show E012 and e012, suggesting a strict pattern. Partial matches could create false positives.

[Answer]:

---

## 2. Guard refusal message tone

What tone should the guard's refusal messages use?

**Options:**
A. Formal and strict: "Access denied. You cannot view other employees' information."  
B. Friendly but firm: "I can only show you your own claims and information."  
C. Brief and factual: "You asked about another employee's ID. I only handle your own data."  
D. Other (please describe)

**Recommended:** B — Matches the desk's helpful tone while being clear about the boundary.

[Answer]:

---

## 3. Agent state structure

The agent needs to track conversation, tokens, steps, and tool results. Should the state be a TypedDict or a Pydantic model?

**Options:**
A. TypedDict (lighter, standard for LangGraph examples)  
B. Pydantic BaseModel (validation, clearer errors)  
C. Plain dict (simplest, matches the return format)  
D. Other (please describe)

**Recommended:** A — TypedDict is the LangGraph pattern and gives type hints without runtime overhead.

[Answer]:

---

## 4. Routing logic after MAX_AI_CALLS

When the agent reaches 4 AI calls and the model still wants tools, what should happen?

**Options:**
A. Stop immediately with an empty reply and all steps collected so far  
B. Stop with a fallback message like "I couldn't answer that here. Please contact the Finance team."  
C. Make one final AI call without tools to force a text answer  
D. Other (please describe)

**Recommended:** A — The test expects `result["reply"]` might be empty: "if it stopped at the limit without one". The handler already has a fallback.

[Answer]:

---

## 5. Tool error handling

If a tool call fails (raises an error), should the agent:

**Options:**
A. Pass the error to the model as a function_response so it can try again or explain  
B. Stop the agent and return the error in the steps  
C. Retry the tool once, then pass the error to the model  
D. Other (please describe)

**Recommended:** A — The model can decide whether to retry with different arguments, call a different tool, or explain the failure. The test shows tool_step() handles exceptions.

[Answer]:

---

## 6. Empty or whitespace-only messages

The guard runs before the agent. Should it handle empty messages, or rely on handler.py's existing check?

**Options:**
A. Guard returns None; handler.py already checks for empty messages before calling the guard  
B. Guard explicitly checks and returns None for empty text  
C. Guard returns a refusal for empty text  
D. Other (please describe)

**Recommended:** A — handler.py checks `if not text` before calling the guard, so the guard can assume text is non-empty.

[Answer]:

---

## Assumptions

Based on reading the existing code, I'm assuming:

1. **LangGraph version 1.2.16** supports `StateGraph`, `START`, `END`, and conditional edges as shown in the LangGraph documentation for that version.

2. **The conversation grows with each turn**: after a tool step, the tool_reply() is appended to the conversation, and the model is called again with the full history.

3. **The agent is async**: handler.py calls `run_with_mcp(lambda session: agent.answer(...))`, so `answer()` must be async.

4. **Tool results are accumulated**: each tool call's result goes into `tool_results` list as `{"name": str, "data": result}` for handler.py to pass to `_add_citations()`.

5. **Steps are added as they happen**: an AI step when `call_model()` returns, a tool step for each tool call.

6. **The final reply is the last model call's text**: if the model stops asking for tools, its text becomes the reply.

Please confirm these assumptions or correct any that are wrong.
