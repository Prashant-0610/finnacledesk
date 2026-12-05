# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Current state:** The function raises `NotImplementedError`. The imports, MODEL_NAME constant, GeminiAPIError class, and @traceable decorator are already in place.

**Changes needed:**
- Measure start time
- Create inner function with retry decorator from tenacity (@retry with stop_after_attempt(3) and wait_exponential(multiplier=1, min=1, max=4))
- Inside inner function: create genai.Client with API key from environment, call generate_content with model, contents, and config
- Extract reply text (or "" if none), extract token counts from usage_metadata
- Calculate duration
- Return dict with reply, usage_metadata, and duration
- Wrap in try-except to catch all failures after retries and raise GeminiAPIError

**Order:** This is the only file change.

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` already tests all requirements:
- Returns answer text
- Returns real token counts from response
- Sends correct parameters to Gemini
- Reports duration
- Retries on failure
- Gives up after 3 attempts
- Live test with real API (skipped by default)

If I wanted to add extra tests (not required), I would create `tests/test_module1_extra.py` for edge cases like missing usage_metadata or empty text responses.

## What I Will Not Do

- Not changing any given files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or the locked test file
- Not adding logging of the API key
- Not changing the `@traceable` decorator or its parameters
- Not changing library versions in `pyproject.toml`
- Not adding new dependencies
- Not implementing conversation history (that's Module 3)
- Not implementing image handling (mentioned in handler but out of scope)
- Not adding error-specific retry logic (retrying all exceptions per requirements)
