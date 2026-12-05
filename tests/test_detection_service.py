
import pytest

from src.services.detection_service import analyze_call


def test_flagged_call():
    call = {
        "call_id": "CALL101",
        "agent_id": "AGENT01",
        "messages": [
            {
                "speaker": "customer",
                "text": "Can you guarantee my loan approval?"
            },
            {
                "speaker": "agent",
                "text": "I guarantee your loan will be approved."
            }
        ]
    }

    result = analyze_call(call)

    assert result["call_id"] == "CALL101"
    assert result["status"] == "flagged"
    assert result["total_violations"] > 0
    assert result["review_required"] is True


def test_call_with_no_rule_match():
    call = {
        "call_id": "CALL102",
        "agent_id": "AGENT02",
        "messages": [
            {
                "speaker": "customer",
                "text": "How can I check my account balance?"
            },
            {
                "speaker": "agent",
                "text": "You can check your balance through the official banking app."
            }
        ]
    }

    result = analyze_call(call)

    assert result["call_id"] == "CALL102"
    assert result["status"] == "no_rule_match"
    assert result["total_violations"] == 0
    assert result["review_required"] is False


def test_invalid_call():
    call = {
        "call_id": "CALL103",
        "agent_id": "AGENT03",
        "messages": []
    }

    with pytest.raises(ValueError):
        analyze_call(call)
