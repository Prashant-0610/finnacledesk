# Requirement Verification Questions - Module 2

## Question 1: Handling incomplete rule headings
When we parse the handbook, should a rule with a heading but no following text (a rule at the very end with no paragraph) be included or skipped?

**Options:**
A. Include it with empty text field (Recommended)
B. Skip it entirely  
C. Treat it as an error and stop the build
D. Other (please describe)

**Why Option A:** The tests expect exactly 12 rules from the handbook. If the last rule has text, we should include it. An empty text is better than skipping and failing the count.

[Answer]:A

---

## Question 2: Score boundary enforcement
The score is "1 minus the cosine distance, kept between 0 and 1". Should we actively clamp the score to this range, or just document that ChromaDB's cosine distance is already in [0, 2]?

**Options:**
A. Clamp with `max(0.0, min(1.0, score))` to enforce boundaries (Recommended)
B. Trust that 1 - distance is naturally in [0, 1] and don't clamp
C. Raise an error if the score is outside [0, 1]
D. Other (please describe)

**Why Option A:** Defensive programming. If ChromaDB ever returns an unexpected distance value (due to floating-point errors or future changes), we guarantee the score stays in the documented range.

[Answer]:A

---

## Question 3: Rule ID matching in reply
When finding rule IDs in the reply, should we match only the strict pattern `[A-Z]+-\d{3}` (e.g., FIN-001), or also catch variations like "fin-001" (lowercase) or "FIN-1" (fewer digits)?

**Options:**
A. Match only the exact pattern `[A-Z]+-\d{3}` (Recommended)
B. Match case-insensitively (FIN-001 or fin-001)
C. Match partial patterns like FIN-1 as well
D. Other (please describe)

**Why Option A:** The handbook uses strict IDs. Gemini is instructed to cite rule IDs in the correct format. Matching only the strict pattern prevents false positives like "FIND-123" or "FIN-1" being treated as rule IDs.

[Answer]:A

---

## Question 4: Order of rule IDs in found_rule_ids
The requirement says "in the order the reply first names them." If the reply says "See FIN-001, also FIN-003, and again FIN-001", should FIN-001 appear once (first occurrence) or twice (preserving all mentions)?

**Options:**
A. Each rule ID appears once, at its first occurrence (Recommended)
B. Each rule ID appears multiple times if mentioned multiple times
C. Sort them alphabetically instead of by mention order
D. Other (please describe)

**Why Option A:** "First names them" suggests first occurrence. Showing a source once is clearer than repeating it. The test `test_only_rule_ids_the_search_found_are_kept` expects `["FIN-001"]` for a reply mentioning FIN-001 twice, confirming this interpretation.

[Answer]:A

---

## Question 5: Empty search results
If the question embedding or ChromaDB query fails (exception or no results), should `search()` return an empty list, raise an error, or return a fallback message?

**Options:**
A. Return an empty list and log the issue (Recommended)
B. Raise an exception and let handler.py catch it
C. Return a list with one dummy passage explaining the error
D. Other (please describe)

**Why Option A:** `handler.py` already checks `if passages:` and falls back to asking Gemini without handbook context. Returning an empty list keeps the error handling in one place and allows the desk to continue working.

[Answer]:A

---

## Question 6: Text extraction boundaries
A rule's text runs "from the end of its heading to the start of the next heading". Should we strip leading/trailing whitespace from each rule's text?

**Options:**
A. Strip whitespace with `.strip()` (Recommended)
B. Keep all whitespace exactly as it appears
C. Strip only leading whitespace, keep trailing
D. Other (please describe)

**Why Option A:** Clean text improves embedding quality and makes the passages more readable. The test expects "2,500" to appear in FIN-001's text without checking for exact whitespace, suggesting we should clean it.

[Answer]:A

---

## Assumptions

1. **Handbook structure is consistent:** Every rule has the pattern `### **RULE-ID Title**` and the cleaning step has already converted the markdown correctly.

2. **ChromaDB returns expected format:** The `query()` method returns a dict with `ids`, `distances`, `metadatas`, and `documents` lists in the same order.

3. **Embedding dimensions match:** The embeddings created by `embed_question()` have the same dimensions as the embeddings stored in ChromaDB (both use `gemini-embedding-2` with the same configuration).

4. **Rule IDs are unique:** No two rules share the same rule ID (FIN-001 appears only once in the handbook).

5. **TOP_K is reasonable:** The constant `TOP_K = 5` is small enough that ChromaDB can return that many results without issues, even if the handbook has only 12 rules.

6. **No concurrent access:** Only one process builds or queries the index at a time (no locking needed).
