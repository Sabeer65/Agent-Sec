"""Shared, lazily created Groq client."""

from functools import lru_cache

import httpx
from groq import Groq

from src.core.config import get_settings


@lru_cache
def get_groq_client() -> Groq:
    """Create the Groq client on first use (not at import) and reuse it."""
    settings = get_settings()
    return Groq(
        api_key=settings.groq_api_key.get_secret_value(),
        # Keep the library's fast 5 s connect limit; only the overall limit is ours.
        timeout=httpx.Timeout(settings.groq_timeout_seconds, connect=5.0),
        max_retries=settings.groq_max_retries,
    )