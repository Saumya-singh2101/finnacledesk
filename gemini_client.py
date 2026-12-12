"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential, RetryError

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    # Step 1: start the timer before the first attempt, so duration covers retries and waits.
    start = time.time()

    # Step 2: define the single attempt as a nested function.
    # tenacity will call this up to 3 times; each call gets a fresh client so we never
    # hold a stale connection across retries.
    def _attempt():
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        return client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction),
        )

    # Step 3+4: wrap _attempt with tenacity and translate RetryError → GeminiAPIError.
    # tenacity raises its own RetryError once all attempts are exhausted, not the original
    # exception, so we catch it here and raise the type that handler.py expects.
    try:
        response = retry(
            stop=stop_after_attempt(3),
            wait=wait_exponential(multiplier=1, min=1, max=4),
        )(_attempt)()
    except RetryError:
        raise GeminiAPIError("Failed to reach Gemini after 3 attempts.")

    # Step 5: validate usage_metadata — never invent or zero-fill token counts.
    meta = response.usage_metadata
    if meta is None:
        raise GeminiAPIError("Gemini returned no usage metadata.")
    input_tokens  = meta.prompt_token_count
    output_tokens = meta.candidates_token_count
    total_tokens  = meta.total_token_count
    if None in (input_tokens, output_tokens, total_tokens):
        raise GeminiAPIError("Gemini returned incomplete token counts.")

    # Step 6: build and return the result dict.
    return {
        "reply": response.text or "",
        "usage_metadata": {
            "input_tokens":  input_tokens,
            "output_tokens": output_tokens,
            "total_tokens":  total_tokens,
        },
        "duration": time.time() - start,
    }
