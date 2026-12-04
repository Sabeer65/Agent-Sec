import groq
import httpx
import ollama
import pytest

from src.core.call_guard import guard_groq, guard_ollama
from src.core.errors import ModelCallError

REQ = httpx.Request("POST", "https://example.invalid")


def _status(cls, code, headers=None):
    resp = httpx.Response(code, headers=headers or {}, request=REQ)
    return cls("boom", response=resp, body=None)


GROQ_CASES = [
    (groq.APITimeoutError(request=REQ), "timeout"),
    (groq.APIConnectionError(request=REQ), "unreachable"),
    (_status(groq.RateLimitError, 429, {"retry-after": "5"}), "rate_limited"),
    (_status(groq.RateLimitError, 429, {"retry-after": "7200"}), "quota_exhausted"),
    (_status(groq.RateLimitError, 429), "rate_limited"),
    (_status(groq.AuthenticationError, 401), "auth"),
    (_status(groq.BadRequestError, 400), "bad_request"),
    (_status(groq.NotFoundError, 404), "bad_request"),
    (_status(groq.InternalServerError, 500), "server_error"),
]

OLLAMA_CASES = [
    (httpx.ReadTimeout("t"), "timeout"),
    (ConnectionError("down"), "unreachable"),
    (ollama.ResponseError("nope", 404), "bad_request"),
    (ollama.ResponseError("oops", 503), "server_error"),
]


@pytest.mark.parametrize("exc,kind", GROQ_CASES)
def test_groq_errors_are_translated(exc, kind):
    with pytest.raises(ModelCallError) as info:
        with guard_groq():
            raise exc
    assert info.value.service == "groq"
    assert info.value.kind == kind


@pytest.mark.parametrize("exc,kind", OLLAMA_CASES)
def test_ollama_errors_are_translated(exc, kind):
    with pytest.raises(ModelCallError) as info:
        with guard_ollama():
            raise exc
    assert info.value.service == "ollama"
    assert info.value.kind == kind


def test_unrelated_errors_pass_through_unchanged():
    with pytest.raises(ValueError):
        with guard_groq():
            raise ValueError("a bug in our own code")