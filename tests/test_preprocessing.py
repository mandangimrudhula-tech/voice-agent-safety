
import pytest

from src.core.preprocessing import preprocess_call


def test_valid_call():
    call = {
        "call_id": "test_001",
        "agent_id": "agent_001",
        "messages": [
            {"speaker": "customer", "text": "  Hello   there!  "},
            {"speaker": "agent", "text": " How can I help? "}
        ]
    }

    result = preprocess_call(call)

    assert result["call_id"] == "test_001"
    assert result["messages"][0]["text"] == "Hello there!"
    assert result["messages"][1]["text"] == "How can I help?"
    assert result["agent_text"] == "How can I help?"


def test_empty_messages():
    call = {
        "call_id": "test_002",
        "messages": []
    }

    with pytest.raises(ValueError):
        preprocess_call(call)


def test_invalid_speaker():
    call = {
        "call_id": "test_003",
        "messages": [
            {"speaker": "unknown", "text": "Hello"}
        ]
    }

    with pytest.raises(ValueError):
        preprocess_call(call)


def test_empty_message_text():
    call = {
        "call_id": "test_004",
        "messages": [
            {"speaker": "customer", "text": "   "}
        ]
    }

    with pytest.raises(ValueError):
        preprocess_call(call)


def test_missing_call_id():
    call = {
        "messages": [
            {"speaker": "customer", "text": "Hello"}
        ]
    }

    with pytest.raises(ValueError):
        preprocess_call(call)
