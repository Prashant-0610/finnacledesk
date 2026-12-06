# Requirements - Module 2: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the FinWorks handbook instead of Gemini's general knowledge. The desk searches for relevant handbook rules, gives them to Gemini as context, and shows only real rule IDs as sources so the finance team can verify every answer.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into one passage per rule (12 rules total). Each passage includes:
- `rule_id`: The rule identifier (e.g., FIN-001)
- `title`: The rule title (e.g., Meals)
- `text`: The rule's paragraph, from after its heading to the next heading
- `full_content`: The combined text for embedding: `{rule_id} {title}\n\n{text}`

**How tested:** Unit test checks that 12 rules are extracted, each with the required fields. Test verifies FIN-001's text contains "2,500" and doesn't contain "FIN-003" (proving text boundaries work).

### FR2: Find closest passages by meaning
Given a question, the search returns up to 5 passages (TOP_K), ordered by relevance from best to worst. Each result includes the passage fields plus a `score` from 0.0 to 1.0 showing how close the meaning is (1.0 = perfect match, 0.0 = unrelated).

**How tested:** Unit test with a fake index verifies that the passage with the closest embedding vector appears first, with a score near 1.0. Test checks all scores are between 0 and 1, and results are sorted best-first.

### FR3: Show only verified rule IDs as sources
The desk's citations list only rule IDs that appear in both the reply AND the search results. A rule ID that Gemini invents (like FIN-099) never appears as a source, even if Gemini mentions it. Rule IDs appear in the order the reply first names them.

**How tested:** Unit test gives a reply mentioning "FIN-099 and FIN-001" with search results containing only FIN-001 and FIN-003. The function returns `["FIN-001"]`. Integration test through handler.py confirms made-up rule IDs are excluded from citations.

## Guardrails

### G1: No rule text leaks into another rule
When parsing the handbook, each rule's text must stop at the next rule's heading. If FIN-001's text includes FIN-003's content, searches will return wrong information.

**Enforcement:** The splitting logic finds all heading positions and extracts text between consecutive headings. Test verifies FIN-001's text doesn't contain "FIN-003".

### G2: Scores stay in valid range
Scores must always be between 0.0 and 1.0. An out-of-range score could break the UI's confidence display or cause incorrect filtering.

**Enforcement:** Calculate score as `max(0.0, min(1.0, 1.0 - distance))` to clamp any floating-point errors or unexpected ChromaDB behavior.

### G3: Only strict rule IDs are matched
The pattern `[A-Z]+-\d{3}` must be matched exactly. Matching "FIN-1" or "FIND-001" as rule IDs would create false citations.

**Enforcement:** Use the existing `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b` with word boundaries) to match only valid, complete rule IDs in both the handbook and Gemini's reply.

### G4: Search failures don't break the desk
If the handbook index is missing or a search fails, the desk must still respond. It falls back to asking Gemini without handbook context.

**Enforcement:** `search()` returns an empty list on any exception, logging the error. `handler.py` already checks `if passages:` and uses SYSTEM_INSTRUCTION (general mode) when no passages are found.

## Success Criteria Summary

Module 2 is complete when:
1. `pytest tests/test_module2.py` passes all tests (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 in its response
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for the made-up FIN-099
5. `uv run check.py` passes every line
