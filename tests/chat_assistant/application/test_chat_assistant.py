from berlin_day_planner.chat_assistant.application.chat_assistant import (
    ChatAssistant,
    ChatRequest,
)
from berlin_day_planner.chat_assistant.application.prompts import SYSTEM_PROMPT


class FakeLLMClient:
    def __init__(self):
        self.messages = None
        self.model = None
        self.max_tokens = None

    def stream(self, messages, model, max_tokens):
        self.messages = messages
        self.model = model
        self.max_tokens = max_tokens
        yield "Hello from the fake LLM!"


class FakeContextBuilder:
    def build(self, result, quality, day_plan=None):
        return "Current map contains 5 places."


def test_chat_assistant_builds_messages():
    fake_llm = FakeLLMClient()
    fake_context = FakeContextBuilder()

    assistant = ChatAssistant(
        llm_client=fake_llm,
        context_builder=fake_context,
    )

    request = ChatRequest(
        exploration_result=None,
        quality_report=None,
        history=[
            {"role": "user", "content": "Find me a cafe."},
        ],
        model="test-model",
        max_tokens=100,
        max_history=10,
    )

    result = assistant.execute(request)

    answer = list(result.chunks)

    assert SYSTEM_PROMPT in fake_llm.messages[0]["content"]
    assert "Current map contains 5 places." in fake_llm.messages[0]["content"]
    assert fake_llm.messages[1]["content"] == "Find me a cafe."
    assert answer == ["Hello from the fake LLM!"]


def test_chat_assistant_limits_conversation_history():
    fake_llm = FakeLLMClient()

    assistant = ChatAssistant(
        llm_client=fake_llm,
        context_builder=FakeContextBuilder(),
    )

    history = [
        {"role": "user", "content": "Message 1"},
        {"role": "assistant", "content": "Message 2"},
        {"role": "user", "content": "Message 3"},
        {"role": "assistant", "content": "Message 4"},
    ]

    request = ChatRequest(
        exploration_result=None,
        quality_report=None,
        history=history,
        model="test-model",
        max_tokens=100,
        max_history=2,
    )

    result = assistant.execute(request)
    list(result.chunks)

    # System message + latest two conversation messages
    assert len(fake_llm.messages) == 3
    assert fake_llm.messages[1]["content"] == "Message 3"
    assert fake_llm.messages[2]["content"] == "Message 4"


def test_chat_assistant_passes_llm_configuration():
    fake_llm = FakeLLMClient()

    assistant = ChatAssistant(
        llm_client=fake_llm,
        context_builder=FakeContextBuilder(),
    )

    request = ChatRequest(
        exploration_result=None,
        quality_report=None,
        history=[],
        model="gpt-test-model",
        max_tokens=500,
        max_history=10,
    )

    result = assistant.execute(request)
    list(result.chunks)

    assert fake_llm.model == "gpt-test-model"
    assert fake_llm.max_tokens == 500
