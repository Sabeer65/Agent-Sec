import pytest

from src.core.config import get_settings


@pytest.fixture
def fake_settings(monkeypatch):
    """Settings load a fake key, so tests never need a real one; the cache is reset around each test."""
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()