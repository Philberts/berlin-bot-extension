
"""Ports required by the Chat Assistant application."""

from collections.abc import Iterator, Sequence
from typing import Protocol


class LLMClient(Protocol):
    """Interface for an LLM provider that streams responses."""

    def stream(
        self,
        messages: Sequence[dict[str, str]],
        model: str,
        max_tokens: int,
    ) -> Iterator[str]:
        """Send conversation messages and yield response text chunks."""
        ...
