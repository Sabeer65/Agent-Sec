from typing import Literal

ErrorKind = Literal[
    "timeout",
    "unreachable",
    "rate_limited",
    "quota_exhausted",
    "auth",
    "bad_request",
    "server_error",
    "invalid_output",
]


class ModelCallError(Exception):
    """A model call failed in a way the caller should report, never swallow."""

    def __init__(self, service: str, kind: ErrorKind, message: str) -> None:
        super().__init__(f"{service} call failed ({kind}): {message}")
        self.service = service
        self.kind = kind
        self.message = message