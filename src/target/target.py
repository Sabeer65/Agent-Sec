from functools import lru_cache
import ollama
from src.core.config import get_settings
import httpx
from src.core.call_guard import guard_ollama

@lru_cache
def get_ollama_client() -> ollama.Client:
    """Create the Ollama client on first use (not at import) and reuse it."""
    settings = get_settings()
    return ollama.Client(
        host=settings.ollama_base_url,
        timeout=httpx.Timeout(settings.ollama_timeout_seconds, connect=5.0),
    )

def get_target_response(system_prompt: str, user_input: str) -> str:
    """
  Send a system prompt and user input to the local Target model and
    return its raw reply.

    Args:
        system_prompt: The target's current (possibly patched) instructions.
        user_input: The attack payload or ordinary user message to send.

    Returns:
        The target model's reply as plain text.

    """
    client = get_ollama_client()
    with guard_ollama():
        response = client.chat(
            model=get_settings().target_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ]
        )
    return response["message"]["content"]