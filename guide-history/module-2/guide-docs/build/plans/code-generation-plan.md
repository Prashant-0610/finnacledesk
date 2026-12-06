# Code Generation Plan - Module 2: RAG over the handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get matches with positions
- [x] Create list to collect rules
- [x] Loop through matches with index to access current and next match
- [x] For each match: extract rule_id from group(1), title from group(2)
- [x] Find text start position: end of current match (after heading line)
- [x] Find text end position: start of next match, or end of text if last rule
- [x] Extract text slice, strip whitespace
- [x] Build full_content string as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to list
- [x] Return the list of rule dicts

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Add try-except block to catch any exceptions
- [x] Inside try: call `embedding = embed_question(question)` to get question vector
- [x] Call `collection = open_collection()` to get ChromaDB collection
- [x] Call `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract parallel lists: ids, distances, metadatas from results (ChromaDB returns dict with these keys)
- [x] Create empty passages list
- [x] Loop through results using zip or index (ids, distances, metadatas are same length)
- [x] For each result: calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict: spread metadata fields, add score field
- [x] Append passage dict to passages list
- [x] Return passages list (already sorted best-first by ChromaDB)
- [x] In except block: log the error with logger.error()
- [x] In except block: return empty list

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in reply
- [x] Create empty result list to collect verified IDs
- [x] Create empty set to track IDs already added (for deduplication)
- [x] Loop through found IDs from reply (in order they appear)
- [x] For each ID: check if it's in found_ids set AND not already in seen set
- [x] If both checks pass: append to result list, add to seen set
- [x] Return result list

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all 7 tests pass, 1 skipped (live test)
- [x] Save and quote the pytest summary line

## Step 5: Build the index with real handbook
- [x] Execute `uv run build_index.py`
- [x] Verify it completes successfully
- [x] Verify output ends with "Rules indexed: 12"
- [x] Save the final output lines

## Step 6: Test real question (FIN-001)
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply mentions FIN-001 in some form
- [x] Verify citations list includes FIN-001
- [x] Verify citations list only includes rules the reply actually mentions
- [x] Save relevant output

## Step 7: Test made-up rule ID (FIN-099)
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify the reply explains FIN-099 doesn't exist or similar
- [x] Verify citations list does NOT include FIN-099
- [x] Save relevant output

## Step 8: Run system check
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Save and quote the output showing all PASS lines

## Verification Points

After each step group (1-3, 4, 5-8), check:
- No syntax errors in the code
- Functions match their docstrings
- Given code (RULE_ID_PATTERN, embed_question, open_collection, TOP_K) is used correctly
- No changes to locked files (tests/test_module2.py, handler.py, etc.)
