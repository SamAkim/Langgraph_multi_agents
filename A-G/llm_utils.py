"""
LLM Utilities
=============
Shared helper for invoking Gemini with retry + exponential backoff
and automatic model fallback on quota / model-not-found errors.
"""
import os
import time

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage

from config import (
    GEMINI_MODEL_PRIORITY,
    GEMINI_TEMPERATURE,
    MAX_RETRIES,
    RETRY_BASE_DELAY,
    RETRY_BACKOFF_FACTOR,
)


def _create_llm(model: str) -> ChatGoogleGenerativeAI:
    """Create a ChatGoogleGenerativeAI instance for the given model."""
    return ChatGoogleGenerativeAI(
        model=model,
        temperature=GEMINI_TEMPERATURE,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
    )


def invoke_llm(messages: list[BaseMessage], caller: str = "") -> str:
    """
    Invoke the Gemini LLM with retry + model fallback.

    1. Tries each model in GEMINI_MODEL_PRIORITY order.
    2. On rate-limit (429) errors: retries with exponential backoff.
    3. On model-not-found (404) errors: skips to next model immediately.
    4. On invalid API key: raises immediately with helpful message.
    5. Returns the response content string.
    """
    tag = f"[{caller}]" if caller else "[LLM]"
    last_error = None

    for model_idx, model in enumerate(GEMINI_MODEL_PRIORITY):
        llm = _create_llm(model)
        delay = RETRY_BASE_DELAY

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                if attempt > 1 or model_idx > 0:
                    print(f"  {tag} Trying model={model}, attempt {attempt}/{MAX_RETRIES}")

                response = llm.invoke(messages)
                return response.content

            except Exception as e:
                last_error = e
                err_str = str(e).lower()

                # ── Invalid API key → stop entirely ────────────────────
                if "api_key_invalid" in err_str:
                    raise RuntimeError(
                        f"Invalid API key. Set a valid GOOGLE_API_KEY in .env\n"
                        f"Get one at: https://aistudio.google.com/apikey"
                    ) from e

                # ── Model not found (404) → skip to next model ─────────
                if "404" in str(e) or "not_found" in err_str:
                    print(f"  {tag} Model '{model}' not available. Skipping...")
                    break  # break inner loop → next model

                # ── Quota / rate-limit (429) → retry with backoff ──────
                if "429" in str(e) or "resource_exhausted" in err_str or "quota" in err_str:
                    if attempt < MAX_RETRIES:
                        print(f"  {tag} Rate limited (model={model}). "
                              f"Retrying in {delay}s... (attempt {attempt}/{MAX_RETRIES})")
                        time.sleep(delay)
                        delay *= RETRY_BACKOFF_FACTOR
                        continue
                    else:
                        print(f"  {tag} Exhausted retries for model={model}. Trying next model...")
                        break  # break inner loop → next model

                # ── Unknown error → raise immediately ──────────────────
                raise

    # All models exhausted
    raise RuntimeError(
        f"\n{'='*60}\n"
        f"  ALL GEMINI MODELS EXHAUSTED\n"
        f"{'='*60}\n"
        f"Models tried: {GEMINI_MODEL_PRIORITY}\n\n"
        f"Your free-tier quota is depleted (limit=0).\n\n"
        f"Options:\n"
        f"  1. Wait 1-2 minutes and run again (quota resets per-minute)\n"
        f"  2. Wait until tomorrow (daily quota resets at midnight PT)\n"
        f"  3. Enable billing: https://ai.google.dev/pricing\n"
        f"  4. Create a new API key with a new project\n\n"
        f"Last error: {last_error}"
    )
