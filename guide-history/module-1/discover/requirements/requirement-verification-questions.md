# Requirement Verification Questions — Module 1

## Q1 — What should `call_gemini()` do when `usage_metadata` is `None`?

**Answer:** Raise `GeminiAPIError` immediately. Returning zero would misrepresent actual token usage in a billing-critical system. Token counts must never be estimated or invented.

## Q2 — What if Gemini returns no text?

**Answer:** Return an empty string (`""`) without raising an error, provided the response otherwise meets the requirements.

## Q3 — Does the duration include retries?

**Answer:** Yes. The duration must represent the total elapsed time, including all retry attempts and waiting periods, as specified in the docstring.

## Q4 — What should the error message say after the final failed attempt?

**Answer:** Return a short, descriptive error message through `GeminiAPIError`, such as:

`Failed to reach Gemini after 3 attempts.`

The `handler.py` module converts this error into a user-friendly response. API keys and configuration settings must never be logged or exposed.

## Q5 — Which names should be used for the token counts?

**Answer:** Read the token counts directly from `usage_metadata` using the following mapping:

| Gemini SDK Field | Application Field |
|---|---|
| `prompt_token_count` | `input_tokens` |
| `candidates_token_count` | `output_tokens` |
| `total_token_count` | `total_tokens` |

Do not estimate, invent, or independently calculate token counts.

## Q6 — What if `usage_metadata` is missing from the response?

**Answer:** Follow the requirement specified in Q1. Raise `GeminiAPIError` immediately rather than returning inaccurate token counts or allowing an unhandled `AttributeError`.

## Q7 — Should each retry be logged?

**Answer:** No additional retry logging is required. Retain the existing `@traceable` instrumentation. API keys and sensitive configuration settings must never be logged.