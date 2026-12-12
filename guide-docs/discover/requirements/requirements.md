# Requirements — Module 1: the Gemini call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that
FinnacleDesk can send a question to Gemini and get back an answer with the real token counts.
The desk must stay responsive when Gemini is temporarily busy, and must report costs honestly.

---

## Functional requirements

**FR-1 — Make the call**  
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and
`client.models.generate_content(model=MODEL_NAME, contents=message_text,
config=types.GenerateContentConfig(system_instruction=system_instruction))`.  
*Test: `test_it_returns_the_answer`, `test_it_sends_the_question_and_the_instruction`.*

**FR-2 — Return the reply text**  
Return the response text as `reply`. If Gemini returns no text, return an empty string `""`
without raising an error, provided the response otherwise meets the requirements (Q2).  
*Test: `test_it_returns_the_answer`.*

**FR-3 — Read and return the real token counts**  
Read the token counts from the response's `usage_metadata` using this exact mapping (Q5):

| Gemini SDK field         | Returned key     |
|--------------------------|------------------|
| `prompt_token_count`     | `input_tokens`   |
| `candidates_token_count` | `output_tokens`  |
| `total_token_count`      | `total_tokens`   |

Return them inside a `usage_metadata` dict. Never estimate, invent, or independently calculate
these numbers.  
If `usage_metadata` is `None`, or if any of the three fields is missing, raise `GeminiAPIError`
immediately (Q1, Q6). Returning zero would misrepresent billing in a cost-critical system.  
*Test: `test_it_returns_the_real_token_counts`.*

**FR-4 — Measure duration**  
Record wall-clock time from the moment of the first attempt to the moment a result or final
error is returned, including all retry waits (Q3). Return it as `duration` (a float, seconds).  
*Test: `test_it_reports_how_long_the_call_took`.*

**FR-5 — Retry on failure**  
If `generate_content` raises any exception, retry: at most 3 attempts in total, with
`tenacity`'s `wait_exponential(multiplier=1, min=1, max=4)` between them. After all 3 attempts
fail, raise `GeminiAPIError("Failed to reach Gemini after 3 attempts.")` (Q4).  
No additional retry logging is required beyond the existing `@traceable` instrumentation (Q7).  
*Tests: `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`.*

---

## Guardrails (what must never happen)

**G-1 — The API key never leaves `.env`.**  
It is read with `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client`. It is
never printed, logged, or written into any file (Q4, Q7). Enforced by: the key check on staged
files (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}"`).

**G-2 — Token counts are never invented.**  
If `usage_metadata` or any count field is absent, `GeminiAPIError` is raised rather than
substituting a number or zero. This keeps LangSmith's cost data trustworthy (Q1, Q6).

**G-3 — Only `gemini_client.py` changes.**  
No given file (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`,
`pyproject.toml`) is modified.

---

## Scope

One function body in one file. No new modules, no schema changes, no UI changes.
