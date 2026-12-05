# Code Generation Plan - Module 1

## Implementation Steps for `call_gemini()` in `gemini_client.py`

- [x] **Step 1:** Record the start time using `time.time()` to measure total duration

- [x] **Step 2:** Define an inner function `_make_call()` that will perform the actual API call and be decorated with retry logic

- [x] **Step 3:** Add the `@retry` decorator from tenacity to `_make_call()` with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - exponential backoff: 1s, 2s, 4s

- [x] **Step 4:** Inside `_make_call()`, create the Gemini client:
  - `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

- [x] **Step 5:** Inside `_make_call()`, call the API:
  - `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`

- [x] **Step 6:** Inside `_make_call()`, return the response object so we can process it outside the retry wrapper

- [x] **Step 7:** Call `_make_call()` inside a try-except block to catch any exceptions after all retries are exhausted

- [x] **Step 8:** In the except block, catch all exceptions and raise `GeminiAPIError` with a descriptive message like "Failed to get response from Gemini after 3 attempts"

- [x] **Step 9:** After successful call, extract the reply text:
  - Use `getattr(response, "text", "")` to safely get text, defaulting to empty string if missing

- [x] **Step 10:** Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

- [x] **Step 11:** Calculate the duration:
  - `duration = time.time() - start_time`

- [x] **Step 12:** Build and return the result dict:
  ```python
  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

- [x] **Step 13:** Remove the `raise NotImplementedError()` line that's currently in the function

## Notes

- The `time` module is already imported at the top of the file
- The `genai`, `types`, and `os` modules are already imported
- The `retry`, `stop_after_attempt`, and `wait_exponential` are already imported from tenacity
- The `@traceable` decorator above the function must stay unchanged
- The function signature must stay as-is: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
