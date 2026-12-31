"""Application use case for the Chat Assistant."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from berlin_day_planner.chat_assistant.application.context_builder import (
    ContextBuilder,
)
from berlin_day_planner.chat_assistant.application.ports import LLMClient
from berlin_day_planner.chat_assistant.application.prompts import SYSTEM_PROMPT


@dataclass(frozen=True)
class ChatRequest:
    """Input required to generate a chat response."""

    exploration_result: object
    quality_report: object
    history: Sequence[dict[str, str]]
    model: str
    max_tokens: int
    max_history: int
    day_plan: object = None


@dataclass(frozen=True)
class ChatResult:
    """Result returned by the Chat Assistant."""

    chunks: Iterator[str]


class ChatAssistant:
    """Coordinate context building and LLM response generation."""

    def __init__(
        self,
        llm_client: LLMClient,
        context_builder: ContextBuilder,
    ) -> None:
        self._llm_client = llm_client
        self._context_builder = context_builder

    def execute(self, request: ChatRequest) -> ChatResult:
        """Generate a streamed response for the user's message."""

        context = self._context_builder.build(
            result=request.exploration_result,
            quality=request.quality_report,
            day_plan=request.day_plan,
        )

        system_message = {
            "role": "system",
            "content": SYSTEM_PROMPT + "\n\n" + context,
        }

        history = (
            request.history[-request.max_history:]
            if request.max_history > 0
            else []
        )

        messages = [system_message, *history]

        chunks = self._llm_client.stream(
            messages=messages,
            model=request.model,
            max_tokens=request.max_tokens,
        )

        return ChatResult(chunks=chunks)
