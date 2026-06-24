"""Provider-agnostic LLM interface.

The agents depend only on this Protocol, so a different provider (a local /
OpenAI-compatible model) can be dropped in later without touching the agents.
"""
from __future__ import annotations

from typing import Protocol


class LLMError(Exception):
    """Raised when the underlying provider call fails."""


class LLMClient(Protocol):
    async def generate(
        self,
        system: str,
        messages: list[dict],
        max_tokens: int = 1500,
        effort: str = "medium",
    ) -> str:
        """Return the assistant's text reply for `system` + `messages`."""
        ...
