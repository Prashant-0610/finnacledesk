# Requirement Verification Questions - Module 1

## Question 1: Error types to retry
When a call to Gemini fails, which types of errors should trigger a retry?

**Options:**
- A) Retry all exceptions (network errors, rate limits, server errors, everything) ✓ **[Recommended]**
- B) Retry only specific error types (e.g., 503 Service Unavailable, 429 Too Many Requests)
- C) Retry only errors with "overloaded" in the message
- D) Other (please describe)

**Why A:** The tests show a generic `RuntimeError("503 The model is overloaded")` being retried. Since we can't predict all transient error types Gemini might return, retrying all exceptions is safer and simpler. The worst case is we retry 3 times before giving up, which is acceptable.

[Answer]:A

---

## Question 2: Empty response handling
If Gemini returns a response object but the text field is empty or None, what should happen?

**Options:**
- A) Return an empty string "" as the reply ✓ **[Recommended]**
- B) Raise GeminiAPIError because an empty reply isn't useful
- C) Retry the call hoping the next attempt has content
- D) Other (please describe)

**Why A:** The docstring says to return "" if there is no text. An empty response is technically a successful call (we got token counts), just with no content. The handler can deal with empty replies.

[Answer]:A

---

## Question 3: Duration measurement
Should the duration include the time spent on all retry attempts, or just the final successful call?

**Options:**
- A) Total time including all retries and waits ✓ **[Recommended]**
- B) Only the time of the final successful call
- C) The sum of all call times, excluding waits between retries
- D) Other (please describe)

**Why A:** From a user and cost perspective, the total time from when we started trying until we got an answer is what matters. This includes wait times between retries.

[Answer]:A

---

## Question 4: Token count extraction safety
If the response object is missing usage_metadata or the token count fields, what should happen?

**Options:**
- A) Raise GeminiAPIError because we can't track costs without tokens ✓ **[Recommended]**
- B) Return zeros for all token counts
- C) Retry the call hoping the next response has metadata
- D) Other (please describe)

**Why A:** The requirement says token counts are never made up. If Gemini doesn't provide them, we can't fake it. LangSmith relies on these for cost tracking. This would be treated as a failed call.

[Answer]:A

---

## Assumptions
1. The `genai.Client` and `generate_content` API work as documented in the Google GenAI SDK.
2. The `@traceable` decorator from LangSmith reads the returned dict's "usage_metadata" field automatically.
3. The GEMINI_API_KEY in `.env` is valid when tests are run with RUN_LIVE=1.
4. Tenacity's retry decorator is applied to an inner function that makes the actual API call, so we can measure total duration from outside.
5. The MODEL_NAME "gemini-3.5-flash-lite" is a valid model identifier for the GenAI API.
