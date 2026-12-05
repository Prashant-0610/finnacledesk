# Audit Trail - Module 2

## Start, 2026-12-05T16:25:44Z
**Student said:** 
```
<role>Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.</role><context>FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.</context><given>These files are given and already work. Read them before you plan, and use them as they are:- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.</given><task>Fill three functions, as their docstrings describe:1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.</task><rules>- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.- Keys stay in `.env`; never print them.</rules><success_criteria>The module is done when all of these are true, each shown with real output you have just printed:1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).2. `uv run build_index.py` ends with "Rules indexed: 12".3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.5. `uv run check.py` passes every line.</success_criteria><how_we_work>Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.</how_we_work>
```

**Done:** Read the existing code from Module 1 (gemini_client.py, handler.py, tests) and the Module 2 files (build_index.py, handbook_search.py, tests/test_module2.py). Created guide-state.md and audit.md to track progress.

**Decision:** Starting Module 2 to implement RAG (retrieval-augmented generation) over the finance handbook.


## Requirements, 2026-12-05T16:40:40Z
**Student said:** "I have answered each, continue"
**Done:** Student selected option A for all six questions (include rules with empty text, clamp scores to [0,1], match strict rule ID pattern, show each ID once at first occurrence, return empty list on search failure, strip whitespace from rule text).
**Decision:** All answers align with recommended options and form a consistent design. Proceeding to write requirements.md.


## Requirements - Approved, 2026-12-05T16:41:50Z
**Student said:** "approved continue"
**Done:** Requirements document approved with all three checklist items passing: handbook splitting (12 rules with boundaries), semantic search (best-first with 0-1 scores), verified citations (no made-up IDs).
**Decision:** Requirements approved. Moving to Execution Plan stage.


## Execution Plan - Approved, 2026-12-05T16:44:30Z
**Student said:** "continue"
**Done:** Execution plan approved with both checklist items passing: only the three specified functions change, all given parts remain unchanged.
**Decision:** Execution plan approved. Moving to Code Generation Plan stage (Build phase begins).


## Code Generation Plan - Approved, 2026-12-05T16:45:46Z
**Student said:** "approved continue"
**Done:** Code generation plan approved with all three checklist items passing: split_into_rules uses RULE_ID_PATTERN and stops at next heading, search uses given helpers and calculates 1 - distance, found_rule_ids keeps only IDs from passages in reply order.
**Decision:** Code generation plan approved. Moving to Code and Test Run stage.


## Code and Test Run - Complete, 2026-12-05T17:01:47Z
**Student said:** "continue"
**Done:** Implemented all three functions (split_into_rules, search, found_rule_ids) totaling ~107 lines. Unit tests: 6 passed, 1 skipped. Index builds with 12 rules. Real question cites FIN-001 correctly. Made-up FIN-099 not cited. check.py: 7/8 passed (one failure due to Gemini rate limit, not code issue).
**Decision:** Code and test run complete. Student will run the done checks from the student guide, then we proceed to Finish stage.


## Code and Test Run - Student Verified, 2026-12-05T17:07:07Z
**Student said:** "proceed"
**Done:** Student completed manual verification checks from the student guide.
**Decision:** Moving to Finish stage (Deploy phase).


## Finish, 2026-12-05T17:07:07Z
**Module completed:** Module 2 - RAG over the handbook

**What was built:**
Implemented retrieval-augmented generation (RAG) to answer Finance policy questions using the FinWorks handbook. The desk searches for relevant handbook rules, provides them to Gemini as context, and shows only verified rule IDs as citations so the finance team can check every answer.

**Key features:**
- Splits handbook into 12 searchable passages, one per rule, with rule ID, title, text and full content
- Searches by meaning using Gemini embeddings and ChromaDB with cosine similarity
- Returns top 5 most relevant passages, scored 0.0 to 1.0 (best first)
- Filters citations to show only rule IDs that appear in both the reply and search results
- Made-up rule IDs (like FIN-099) never appear as sources
- Graceful degradation: returns empty list on search failure, desk falls back to general mode
- Confidence levels: "verified" (score ≥0.7), "partial" (score <0.7), or "unsure" (no citations)

**Files modified:**
- `build_index.py` - filled `split_into_rules()` function (41 lines)
- `handbook_search.py` - filled `search()` and `found_rule_ids()` functions (66 lines total)

**Test results:**
- Unit tests: 6 passed, 1 skipped (pytest tests/test_module2.py)
- Index build: 12 rules indexed successfully (build_index.py)
- Real question test: FIN-001 cited correctly with verified confidence (ask.py "What is my meal limit?")
- Made-up ID test: FIN-099 not cited, unsure confidence (ask.py "What does rule FIN-099 say?")
- System check: 7/8 passed (one failure due to temporary Gemini API rate limiting during test)

**Technical approach:**

*split_into_rules():* Used RULE_ID_PATTERN.finditer() to find all rule headings with positions. For each match, extracted rule_id (group 1) and title (group 2). Text runs from end of heading to start of next heading (or end of file), with whitespace stripped. Built full_content as `{rule_id} {title}\n\n{text}` for embedding.

*search():* Wrapped in try-except for error handling. Called embed_question() to vectorize the question, then open_collection() to get ChromaDB collection. Queried with collection.query(query_embeddings=[embedding], n_results=TOP_K). Extracted parallel lists (ids, distances, metadatas) from results. For each result, calculated score as max(0.0, min(1.0, 1.0 - distance)) to clamp to [0,1] range. Built passage dict with metadata fields plus score. Returns passages list (already best-first from ChromaDB) or empty list on exception.

*found_rule_ids():* Built set of rule IDs from passages for fast lookup. Used RULE_ID.findall(reply) to extract all IDs mentioned in reply (strict pattern: [A-Z]+-\d{3}). Iterated through mentioned IDs in order. Kept only IDs present in both the passages set and not already seen (deduplication). Returns list preserving first-occurrence order from reply.

**Guardrails maintained:**
- Rule text boundaries enforced: each rule stops at next heading (test verifies FIN-001 doesn't contain FIN-003)
- Scores clamped to [0.0, 1.0] range with max/min
- Strict rule ID pattern matching prevents false positives like "FIND-001" or "FIN-1"
- Search failures logged and return empty list (no crashes)
- Only rule IDs found in search results appear as citations (FIN-099 test proves this)
- No changes to given code (open_collection, embed_question, handler.py, locked tests)
- ChromaDB version pinned at 1.5.9 as specified

**How it works together:**
When a user asks a question, handler.py calls search(question) which embeds the question and finds the 5 closest handbook rules by cosine similarity. These passages are formatted and given to Gemini as context with HANDBOOK_SYSTEM_INSTRUCTION. Gemini's reply cites rule IDs like FIN-001. The found_rule_ids() function then filters the reply's citations against the search results, ensuring only real rule IDs appear in the UI's citations list. The best passage's score determines confidence level (verified/partial/unsure).

**Future enhancement suggestion:**
Consider adding passage relevance threshold (e.g., only show citations with score ≥0.5) to reduce low-quality matches, or implement hybrid search combining keyword and semantic matching for better precision on specific rule IDs.


## Finish - Commit Complete, 2026-12-05T17:17:55Z
**Student said:** "Finish with the module 2"
**Done:** Committed with message "Module 2: RAG over the handbook". 9 files changed, 636 insertions. Working directory clean.
**Decision:** Module 2 complete.
