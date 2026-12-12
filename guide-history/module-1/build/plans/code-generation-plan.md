# Code Generation Plan — Module 1: the Gemini call

One function body in one file. Steps are listed in the order they will be written.

---

## Steps

- [ ] **Step 1 — Start the timer**
  Add `start = time.time()` as the first line of `call_gemini()`, before anything else.
  This ensures `duration` includes every retry and every wait period.

- [ ] **Step 2 — Define the inner callable that tenacity will retry**
  Define a nested function `_attempt()` (or use an inline retry call) that:
  - constructs `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`,
  - calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`,
  - returns the raw response object.

  **Why a nested function?** tenacity's `@retry` decorator works cleanest on a callable. A
  nested function keeps `call_gemini()`'s signature and `@traceable` decorator untouched.

- [ ] **Step 3 — Wrap `_attempt` with tenacity retry logic**
  Apply `retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
  to `_attempt`. Catch the `tenacity.RetryError` that tenacity raises after the final failure
  and re-raise it as `GeminiAPIError("Failed to reach Gemini after 3 attempts.")`.

  **Why catch `RetryError`?** When tenacity exhausts all attempts it raises its own
  `RetryError`, not the original exception. We catch that and raise our own `GeminiAPIError`
  so `handler.py` gets the type it expects.

- [ ] **Step 4 — Call `_attempt()` and catch total failure**
  ```python
  try:
      response = retry(...)(attempt)()
  except RetryError:
      raise GeminiAPIError("Failed to reach Gemini after 3 attempts.")
  ```

- [ ] **Step 5 — Validate `usage_metadata`**
  After a successful response:
  ```python
  meta = response.usage_metadata
  if meta is None:
      raise GeminiAPIError("Gemini returned no usage metadata.")
  ```
  Then read each field, raising `GeminiAPIError` if any is `None`:
  ```python
  input_tokens  = meta.prompt_token_count
  output_tokens = meta.candidates_token_count
  total_tokens  = meta.total_token_count
  if None in (input_tokens, output_tokens, total_tokens):
      raise GeminiAPIError("Gemini returned incomplete token counts.")
  ```

  **Why raise on `None` fields?** A missing count would silently corrupt LangSmith cost data.
  Failing loudly lets the operator notice and fix it rather than trusting wrong numbers.

- [ ] **Step 6 — Build and return the result dict**
  ```python
  return {
      "reply": response.text or "",
      "usage_metadata": {
          "input_tokens":  input_tokens,
          "output_tokens": output_tokens,
          "total_tokens":  total_tokens,
      },
      "duration": time.time() - start,
  }
  ```

---

## Constraints this plan honours

| Constraint | How |
|------------|-----|
| `@traceable` line stays untouched | Only the function body is written; the decorator line above it is not touched |
| Exact SDK call signature | Step 2 uses the literal call from the rules |
| `stop_after_attempt(3)` + `wait_exponential(multiplier=1, min=1, max=4)` | Step 3 |
| `GeminiAPIError` on total failure | Step 4 catches `RetryError` and re-raises |
| Token counts never invented | Step 5 raises on `None` metadata or fields |
| Key never printed or logged | `os.getenv(...)` passed directly; no log statement touches it |
| Only `gemini_client.py` changes | All steps are inside one function body |
