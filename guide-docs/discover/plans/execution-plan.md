# Execution Plan - Module 2: RAG over the handbook

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**What:** Fill the function body to parse the cleaned handbook markdown into individual rule passages.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of the heading line to the start of the next heading (or end of file)
- Strip whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**Why this order:** This must work first, as the index can't be built without splitting the handbook.

### 2. `handbook_search.py` - `search()` function
**What:** Fill the function to query ChromaDB for the TOP_K most relevant passages.

**How:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the ChromaDB collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to find closest passages
- Extract results from ChromaDB's response (ids, distances, metadatas all parallel lists)
- For each result, build a dict with metadata fields plus `score = max(0.0, min(1.0, 1.0 - distance))`
- Return the list (already best-first from ChromaDB)
- On any exception, log the error and return empty list

**Why this order:** Index building must succeed before we can test search. This comes after split_into_rules().

### 3. `handbook_search.py` - `found_rule_ids()` function
**What:** Fill the function to filter the reply's cited rule IDs against the search results.

**How:**
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- Keep only IDs that appear in the passages set, preserving first-occurrence order
- Use a set to track already-seen IDs (so each appears once)
- Return the filtered list

**Why this order:** This is pure Python logic with no dependencies, can be implemented last and tested independently.

## Tests to Run

### Unit tests (all three functions)
- `uv run pytest tests/test_module2.py` - locked test file covers all three functions
- Expected: 7 passed, 1 skipped (live test)

### Integration test 1: Build the index
- `uv run build_index.py` - should end with "Rules indexed: 12"
- Verifies split_into_rules() works with real handbook

### Integration test 2: Real question with real rule
- `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
- Verifies search() finds relevant passages and found_rule_ids() keeps real IDs

### Integration test 3: Made-up rule ID
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099
- Verifies found_rule_ids() excludes IDs not in search results

### System check
- `uv run check.py` - must pass all checks

## What We Will Not Do

- **Not changing the given functions:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `clean_markdown()`, `download_handbook()` are all given and working
- **Not changing handler.py:** It already calls our functions correctly
- **Not changing the locked test file:** `tests/test_module2.py` must remain unchanged
- **Not adding configuration:** TOP_K=5, RULE_ID pattern, and collection name are already defined
- **Not adding new dependencies:** All required libraries (chromadb 1.5.9, google-genai, etc.) are already in pyproject.toml
- **Not building a UI for search:** The existing chat page already shows citations and confidence levels
- **Not implementing RAG without search:** If the index is missing, handler.py already falls back to asking Gemini without handbook context

## Work Estimate

This is one small unit of work: three functions totaling approximately 50-60 lines of code. All three functions are independent and can be implemented in sequence, then tested together.
