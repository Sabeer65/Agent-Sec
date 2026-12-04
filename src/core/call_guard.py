"""Turn library errors from Groq and Ollama calls into ModelCallError."""
from collections.abc import Generator
from contextlib import contextmanager

import groq
import httpx
import ollama

from src.core.errors import ErrorKind, ModelCallError

QUOTA_RETRY_AFTER_SECONDS = 60.0


def _rate_limit_kind(e: groq.RateLimitError) -> ErrorKind:
    raw = e.response.headers.get("retry-after")
    try:
        wait = float(raw) if raw is not None else 0.0
    except ValueError:
        return "rate_limited"
    return "quota_exhausted" if wait > QUOTA_RETRY_AFTER_SECONDS else "rate_limited"


@contextmanager
def guard_groq() -> Generator[None]:
    """Run the body; re-raise any Groq failure as ModelCallError."""
    try:
        yield
    except groq.APITimeoutError as e:  # must precede APIConnectionError
        raise ModelCallError("groq", "timeout", "request timed out") from e
    except groq.APIConnectionError as e:
        raise ModelCallError("groq", "unreachable", "could not connect") from e
    except groq.RateLimitError as e:
        raise ModelCallError("groq", _rate_limit_kind(e), "rate limit hit (429)") from e
    except groq.AuthenticationError as e:
        raise ModelCallError("groq", "auth", "API key rejected") from e
    except groq.InternalServerError as e:
        raise ModelCallError("groq", "server_error", "Groq server error") from e
    except groq.APIStatusError as e:
        raise ModelCallError("groq", "bad_request", f"HTTP {e.status_code}") from e


@contextmanager
def guard_ollama() -> Generator[None]:
    """Run the body; re-raise any Ollama failure as ModelCallError."""
    try:
        yield
    except httpx.TimeoutException as e:
        raise ModelCallError("ollama", "timeout", "no reply within the timeout") from e
    except ConnectionError as e:
        # Ollama's own wrapper; a timeout was once seen arriving this way too.
        raise ModelCallError("ollama", "unreachable", "unreachable or timed out") from e
    except ollama.ResponseError as e:
        kind: ErrorKind = "server_error" if e.status_code >= 500 else "bad_request"
        raise ModelCallError("ollama", kind, f"HTTP {e.status_code}") from e