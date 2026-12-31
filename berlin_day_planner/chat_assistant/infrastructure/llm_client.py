
"""OpenAI-compatible LLM infrastructure adapter."""

from collections.abc import Iterator, Sequence
from typing import Any


class OpenAICompatibleLLMClient:
    """Streams responses from an OpenAI-compatible API."""

    def __init__(self, client: Any) -> None:
        self._client = client

    def stream(
        self,
        messages: Sequence[dict[str, str]],
        model: str,
        max_tokens: int,
    ) -> Iterator[str]:
        """Send messages to the LLM and yield text chunks."""

        response = self._client.chat.completions.create(
            model=model,
            messages=list(messages),
            temperature=0.2,
            max_tokens=max_tokens,
            stream=True,
        )

        for chunk in response:
            if (
                chunk.choices
                and chunk.choices[0].delta
                and chunk.choices[0].delta.content
            ):
                yield chunk.choices[0].delta.content
