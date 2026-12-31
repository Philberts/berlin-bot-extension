
from types import SimpleNamespace

from berlin_day_planner.chat_assistant.infrastructure.llm_client import (
    OpenAICompatibleLLMClient,
)


class FakeSDKClient:
    """Fake OpenAI-compatible SDK client."""

    def __init__(self):
        self.received_arguments = None

        self.chat = SimpleNamespace(
            completions=SimpleNamespace(create=self.create)
        )

    def create(self, **kwargs):
        self.received_arguments = kwargs

        return [
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="Hello ")
                    )
                ]
            ),
            SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        delta=SimpleNamespace(content="Berlin!")
                    )
                ]
            ),
        ]


def test_llm_client_streams_response_chunks():
    fake_sdk = FakeSDKClient()
    llm = OpenAICompatibleLLMClient(fake_sdk)

    messages = [{"role": "user", "content": "Hello"}]

    answer = list(
        llm.stream(
            messages=messages,
            model="test-model",
            max_tokens=100,
        )
    )

    assert answer == ["Hello ", "Berlin!"]


def test_llm_client_passes_arguments_to_provider():
    fake_sdk = FakeSDKClient()
    llm = OpenAICompatibleLLMClient(fake_sdk)

    list(
        llm.stream(
            messages=[{"role": "user", "content": "Hello"}],
            model="test-model",
            max_tokens=100,
        )
    )

    assert fake_sdk.received_arguments["model"] == "test-model"
    assert fake_sdk.received_arguments["max_tokens"] == 100
    assert fake_sdk.received_arguments["stream"] is True
    assert fake_sdk.received_arguments["temperature"] == 0.2
