# Execution Plan — Module 1: the Gemini call

## What changes

| File | Action | Reason |
|------|--------|--------|
| `gemini_client.py` | Fill the body of `call_gemini()` | The only deliverable for this module |

No other file is touched. All given files stay exactly as they are.

---

## What gets built, in order

### Step 1 — The retry wrapper
Wrap the Gemini call with tenacity's `@retry` decorator (or an equivalent inline `retry` call)
configured to:
- allow at most 3 attempts total (`stop_after_attempt(3)`),
- wait a growing amount between attempts (`wait_exponential(multiplier=1, min=1, max=4)`),
- catch any exception and re-raise as `GeminiAPIError("Failed to reach Gemini after 3 attempts.")` once all attempts are exhausted.

**Why tenacity?** It is already imported in `gemini_client.py` and listed in `pyproject.toml`.
Writing the retry loop by hand would be more code and easier to get wrong.

### Step 2 — The Gemini call
Inside the retry wrapper:
1. Create the client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`.
2. Call: `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
3. Return the result to the wrapper.

**Why construct the client inside the loop?** The rules say to call `genai.Client(...)` as part
of the call. Constructing it fresh each attempt also avoids holding a stale connection object
across retries.

### Step 3 — Read token counts
After a successful call, read from `response.usage_metadata`:
- `prompt_token_count` → `input_tokens`
- `candidates_token_count` → `output_tokens`
- `total_token_count` → `total_tokens`

If `usage_metadata` is `None` or any field is missing, raise `GeminiAPIError` immediately.

### Step 4 — Build and return the dict
Return:
```python
{
    "reply": response.text or "",
    "usage_metadata": {
        "input_tokens": ...,
        "output_tokens": ...,
        "total_tokens": ...,
    },
    "duration": <elapsed seconds as float>,
}
```

Duration is measured with `time.time()` around the entire attempt sequence (already imported).

---

## Tests that must pass

All six tests in `tests/test_module1.py` (the live test is skipped unless `RUN_LIVE=1`):

| Test | What it checks |
|------|----------------|
| `test_it_returns_the_answer` | `reply` matches the fake response text |
| `test_it_returns_the_real_token_counts` | `usage_metadata` dict matches the fake counts |
| `test_it_sends_the_question_and_the_instruction` | Correct model, contents, and config passed to the SDK |
| `test_it_reports_how_long_the_call_took` | `duration` is a non-negative number |
| `test_a_failure_is_retried` | One failure then success = 2 SDK calls total |
| `test_it_gives_up_after_three_attempts` | Three consecutive failures = exactly 3 SDK calls, then `GeminiAPIError` |

---

## What is not in scope

- No changes to `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, or `pyproject.toml`.
- No conversation history (Module 3).
- No image support (future module).
- No new application modules or endpoints.
