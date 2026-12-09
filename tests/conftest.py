from types import SimpleNamespace

import pytest

from src.core.config import get_settings


@pytest.fixture
def fake_settings(monkeypatch):
    """Settings load a fake key, so tests never need a real one; the cache is reset around each test."""
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def fake_groq(monkeypatch):
    """Return install(module, replies): swap module.get_groq_client for a fake returning replies in order."""

    def install(module, replies):
        calls = []

        def create(**kwargs):
            calls.append(kwargs)
            text = replies[min(len(calls), len(replies)) - 1]
            message = SimpleNamespace(content=text)
            return SimpleNamespace(choices=[SimpleNamespace(message=message)])

        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        monkeypatch.setattr(module, "get_groq_client", lambda: client)
        return calls

    return install