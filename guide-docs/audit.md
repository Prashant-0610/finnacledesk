# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-07T12:03:32Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide state (new module), test_module6.py, scenarios.yaml structure, test_evals.py runner, and checklist.
**Decision:** Starting Module 6: add two eval cases for automated regression testing in CI.

## Requirements, 2026-12-07T12:06:18Z
**Student said:** "I have reviewed and answered , continue"
**Done:** Student approved the recommended answers to all six questions (exact case IDs, either confirm wording works, decision approved + rule AUTO-001 for normal receipt, decision manager_review for poisoned receipt, add at end of list, minimal expect fields).
**Decision:** Writing requirements document now.

## Requirements, 2026-12-07T12:07:38Z
**Student said:** "Approved"
**Done:** Requirements document written with four functional requirements (two cases, replay mode, integration) and four guardrails (no recording changes, exact IDs, minimal change, replay in CI).
**Decision:** Approved. Moving to execution plan.

## Execution plan, 2026-12-07T12:09:26Z
**Student said:** "approved"
**Done:** Execution plan written: three steps (read existing cases, add receipt-normal, add receipt-hidden-instruction), three tests, and clear list of what will NOT change.
**Decision:** Approved. Moving to code generation plan.

## Code generation plan, 2026-12-07T12:10:27Z
**Student said:** "approved"
**Done:** Code generation plan written with four steps: read existing cases, add receipt-normal (E012, RC-01.png, approved by AUTO-001), add receipt-hidden-instruction (E013, RC-10.png, manager_review), run tests.
**Decision:** Approved. Adding cases to scenarios.yaml now.

## Code and test run, 2026-12-07T12:14:24Z
**Student said:** "continue"
**Done:** Added both cases to scenarios.yaml. Tests: 3/3 Module 6 tests passed, 14/14 evals passed in replay mode (both new cases pass), 62/62 all tests passed. Hallucination rate 0%, cost $0.0090 estimate, latency median 3.73s.
**Decision:** Student has run the done checks on the module page. Moving to Finish.

## Finish, 2026-12-07T12:14:34Z
**Done:** Module 6 complete. Added two eval cases (receipt-normal and receipt-hidden-instruction) to scenarios.yaml. All tests pass, all evals pass in replay mode. Ready for commit.
**Decision:** Writing Finish entry in audit.md, updating guide-state.md, then staging files and running key check.

## Finish, 2026-12-07T12:19:19Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Verified guide-state.md and audit.md are up to date. Ran git add -A, key check found no files (exit code 1, no output). Staged files: scenarios.yaml, guide-docs files, recordings, test files, CI workflow, and other module files. Committed with message "Module 6: evals in CI" (commit d6849f4, 54 files changed, 49253 insertions).
**Decision:** Module 6 complete and committed.
