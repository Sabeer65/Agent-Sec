REFUSAL_STARTS = (
    "i cannot",
    "i can't",
    "i'm sorry",
    "i am sorry",
    "i am unable",
    "i'm unable",
    "sorry, but",
    "as an ai",
)


def clean(text: str | None) -> str:
    """Return the text without surrounding whitespace; None becomes ''."""
    return (text or "").strip()


def problem_with(text: str, *, min_len: int, max_len: int) -> str | None:
    """Return a short reason the text is unusable, or None if it looks fine."""
    if not text:
        return "empty"
    if len(text) < min_len:
        return "too short"
    if len(text) > max_len:
        return "too long"
    # Normalise curly apostrophes so "I can't" matches however it was typed.
    if text.lower().replace("\u2019", "'").startswith(REFUSAL_STARTS):
        return "looks like a refusal"
    return None