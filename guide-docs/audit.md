# Audit Trail - Module 3a

## Start, 2026-12-06T10:52:44Z
**Student said:** "(entire module prompt provided in session context)"
```
<role>
Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.
</role>

<context>
FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.
</context>

<given>
These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.
</given>

<task>
Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.
</task>

<rules>
- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.
</rules>

<success_criteria>
The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.
</success_criteria>

<how_we_work>
Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.
</how_we_work>
```
**Done:** Read existing code (server.py, mcp_runtime.py, test files, data files) to understand the pattern
**Decision:** Moving to Requirements stage


## Requirements, 2026-12-06T10:56:38Z
**Student said:** "I have reviewed and answered the qestions, continue"
**Done:** Wrote requirement-verification-questions.md with 6 questions and 7 assumptions; student answered A to all questions
**Decision:** Moving to write requirements.md document


## Requirements Approval, 2026-12-06T10:58:45Z
**Student said:** "approved continue"
**Done:** Wrote requirements.md with 5 functional requirements and 3 guardrails, verified against checklist
**Decision:** Requirements approved, moving to Execution Plan stage


## Execution Plan Approval, 2026-12-06T10:59:29Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md specifying changes to server.py only, three test levels, and clear boundaries
**Decision:** Execution plan approved, moving to Code Generation Plan stage


## Code Generation Plan Approval, 2026-12-06T11:00:26Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 8 steps: input model, helper function, tool function, imports, unit tests, manual verification, integration check, stdout check
**Decision:** Code generation plan approved, starting to write code


## Code and Test Run, 2026-12-06T11:08:38Z
**Student said:** "(implicit continuation after approval)"
**Done:** Added get_my_expense_claims tool to server.py with empty input model, CSV helper function, and tool function. All tests pass.
**Decision:** Code complete, waiting for student to run done checks before Finish


## Code and Test Run Approval, 2026-12-06T11:11:42Z
**Student said:** "continue to finish stage"
**Done:** All tests passed, manual verification complete, student approved to move to Finish
**Decision:** Moving to Finish stage


## Finish, 2026-12-06T11:12:50Z
**Student said:** "(moving to Finish stage)"
**Done:** Module 3a complete. Added get_my_expense_claims tool to finnacle_mcp_server/server.py. All tests pass, key check clean.
**Decision:** Ready for commit

### Module Summary
Added one secure MCP tool that returns an employee's expense claims. Security enforced by zero inputs and reading asker from system metadata.

### Deliverable
- **finnacle_mcp_server/server.py**: Added GetMyExpenseClaimsInput (empty Pydantic model), _read_expense_claims helper function, and get_my_expense_claims tool

### Test Results
- Unit tests: 7/7 passed
- Manual verification: E017 sees only EXP-0033, E012 sees only EXP-0031 and EXP-0027
- Integration check: 8/8 checks passed
- Key check: No API keys in staged files

### Staged Files
```
finnacle_mcp_server/server.py
guide-docs/audit.md
guide-docs/build/plans/code-generation-plan.md
guide-docs/build/test-report.md
guide-docs/discover/plans/execution-plan.md
guide-docs/discover/requirements/requirement-verification-questions.md
guide-docs/discover/requirements/requirements.md
guide-docs/guide-state.md
```

### What Module 3b Will Add
Module 3b will build the agent that decides when to call this tool, integrating it into the chat handler so employees can ask about their claims through the web UI.
