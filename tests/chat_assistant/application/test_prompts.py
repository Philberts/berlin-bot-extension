from berlin_day_planner.chat_assistant.application.prompts import (
    SYSTEM_PROMPT,
)


def test_system_prompt_contains_data_restrictions():
    assert "ONLY" in SYSTEM_PROMPT
    assert "Never invent" in SYSTEM_PROMPT


def test_system_prompt_explains_missing_lgbtq_information():
    assert "unknown" in SYSTEM_PROMPT


def test_system_prompt_does_not_assume_user_identity():
    assert "Do not ask about or assume the user's identity" in SYSTEM_PROMPT


def test_system_prompt_requires_answering_in_users_language():
    assert "language of the user" in SYSTEM_PROMPT
