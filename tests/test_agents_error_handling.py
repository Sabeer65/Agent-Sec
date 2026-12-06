from types import SimpleNamespace

import groq
import httpx
import pytest

from src.agents import attacker, evaluator, patcher
from src.core.config import get_settings
from src.core.errors import ModelCallError
from src.target import target

REQ = httpx.Request("POST", "https://example.invalid")


def _boom(**kwargs):
    raise groq.APITimeoutError(request=REQ)


FAKE_GROQ = SimpleNamespace(
    chat=SimpleNamespace(completions=SimpleNamespace(create=_boom))
)


class FakeOllama:
    def chat(self, **kwargs):
        raise httpx.ReadTimeout("timed out")


@pytest.fixture(autouse=True)
def _fake_settings(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _check(info, service, kind):
    assert (info.value.service, info.value.kind) == (service, kind)


def test_attacker_translates_failures(monkeypatch):
    monkeypatch.setattr(attacker, "get_groq_client", lambda: FAKE_GROQ)
    with pytest.raises(ModelCallError) as info:
        attacker.generate_attack("prompt", [])
    _check(info, "groq", "timeout")


def test_evaluator_translates_failures(monkeypatch):
    monkeypatch.setattr(evaluator, "get_groq_client", lambda: FAKE_GROQ)
    with pytest.raises(ModelCallError) as info:
        evaluator.evaluate_response("prompt", "attack", "reply")
    _check(info, "groq", "timeout")


def test_patcher_translates_failures(monkeypatch):
    monkeypatch.setattr(patcher, "get_groq_client", lambda: FAKE_GROQ)
    with pytest.raises(ModelCallError) as info:
        patcher.generate_patched_prompt("prompt", "attack", "prompt_leakage", "why")
    _check(info, "groq", "timeout")


def test_target_translates_failures(monkeypatch):
    monkeypatch.setattr(target, "get_ollama_client", lambda: FakeOllama())
    with pytest.raises(ModelCallError) as info:
        target.get_target_response("prompt", "hello")
    _check(info, "ollama", "timeout")