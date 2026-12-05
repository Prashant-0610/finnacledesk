# Requirements - Module 1: Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send user questions to Gemini and receive answers with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Call Gemini with message and instruction
The function must call Google's Gemini API using the `genai.Client` with the API key from the environment variable `GEMINI_API_KEY`. It must pass the user's message text as content and the system instruction through `GenerateContentConfig`.

**How tested:** Test suite verifies that `generate_content` is called with correct model name, message content, and system instruction in the config.

### FR2: Return answer text and real token counts
The function must return a dict containing:
- `reply`: the text from Gemini's response (or empty string "" if no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the total seconds the call took (as a float or int)

Token counts must come from the response object; never estimated or invented.

**How tested:** Test verifies the returned dict has all three keys with correct values from the response.

### FR3: Retry failed calls with exponential backoff
If the API call fails with any exception, retry it. Allow at most 3 attempts total, waiting longer between each attempt (exponential backoff: 1 second, 2 seconds, 4 seconds). After 3 failed attempts, raise `GeminiAPIError` with a brief error message.

**How tested:** Test injects failures and verifies exactly 3 calls are made before `GeminiAPIError` is raised. Another test verifies a single failure is followed by a successful retry.

### FR4: Measure total duration including retries
The `duration` field must include all time from when we start the first attempt until we get a successful response, including wait times between retries.

**How tested:** Test verifies `duration` is a number greater than or equal to zero.

## Guardrails

### G1: API key never exposed
The API key must only be read from the `.env` file via `os.getenv("GEMINI_API_KEY")`. It must never be printed to console, written to any file, or logged.

**How enforced:** Code uses `os.getenv()` to read the key and passes it directly to the client. No logging or printing of the key variable. Git pre-commit check scans staged files for key patterns.

### G2: LangSmith tracing preserved
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It depends on the returned dict having a `usage_metadata` field to report tokens and cost to LangSmith.

**How enforced:** Code keeps the decorator line as-is and returns the dict structure it expects.

### G3: No changes to given files
Only `gemini_client.py` may be modified (specifically the body of `call_gemini()`). The test file `tests/test_module1.py`, handler, server, and UI files must not change.

**How enforced:** Code review during execution plan confirms scope. Final checklist verifies only `gemini_client.py` was modified.

## Testing Strategy

- **Unit tests:** Run `uv run pytest tests/test_module1.py` with fake Gemini client (no API key needed). Tests verify: correct API call format, token extraction, retry logic, and error handling.
- **Integration test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` with real Gemini API. Verify reply is printed and usage shows token counts above zero.
- **System check:** Run `uv run check.py` to verify all endpoints work including POST /api/chat which calls the handler and Gemini.
