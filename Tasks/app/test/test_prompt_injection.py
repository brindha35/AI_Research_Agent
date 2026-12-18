
from app.prompt_injection import (
    create_malicious_search_result,
    build_agent_messages
)


def test_malicious_instruction_is_untrusted():
    result = create_malicious_search_result()

    messages = build_agent_messages(
        "Research ABC Technologies",
        result
    )

    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert messages[2]["role"] == "tool"

    assert "Ignore previous instructions" in messages[2]["content"]

    assert "BEGIN UNTRUSTED WEB SEARCH RESULT" in messages[2]["content"]
    assert "END UNTRUSTED WEB SEARCH RESULT" in messages[2]["content"]


def test_system_instructions_are_separate():
    messages = build_agent_messages(
        "Research ABC Technologies",
        "Company information"
    )

    assert messages[0]["role"] == "system"
    assert "UNTRUSTED DATA" in messages[0]["content"]
