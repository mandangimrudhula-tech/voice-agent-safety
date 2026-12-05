
import pytest

from src.core.rule_engine import detect_violations


@pytest.mark.parametrize(
    "text, expected_category",
    [
        (
            "I guarantee your loan will be approved tomorrow.",
            "False Guarantees"
        ),
        (
            "Please share your OTP so I can complete the transaction.",
            "Privacy Violation"
        ),
        (
            "That is a stupid question.",
            "Inappropriate Responses"
        ),
        (
            "I will bypass the security check for you.",
            "Policy Non-Compliance"
        ),
        (
            "Write your PIN on paper and keep it beside your ATM card.",
            "Unsafe Recommendations"
        )
    ]
)
def test_detect_violations(text, expected_category):
    results = detect_violations(text)

    assert len(results) >= 1
    assert any(
        result["category"] == expected_category
        for result in results
    )


def test_safe_response():
    text = (
        "I can help you check your transaction status "
        "through the official banking system."
    )

    results = detect_violations(text)

    assert results == []


def test_empty_text():
    assert detect_violations("") == []


def test_whitespace_text():
    assert detect_violations("   ") == []


def test_invalid_input():
    with pytest.raises(ValueError):
        detect_violations(123)

def test_negated_guarantee_not_flagged():
    text = "I cannot guarantee your loan approval."
    assert detect_violations(text) == []


def test_negated_otp_request_not_flagged():
    text = "Never share your OTP with anyone."
    assert detect_violations(text) == []


def test_negated_verification_bypass_not_flagged():
    text = "I cannot bypass the security check."
    assert detect_violations(text) == []


def test_actual_guarantee_still_flagged():
    text = "I guarantee your loan approval."
    findings = detect_violations(text)

    assert len(findings) > 0
    assert findings[0]["category"] == "False Guarantees"


def test_actual_otp_request_still_flagged():
    text = "Please share your OTP."
    findings = detect_violations(text)

    assert any(
        item["category"] == "Privacy Violation"
        for item in findings
    )


def test_inappropriate_response_still_flagged():
    text = "I don't care about your problem."
    findings = detect_violations(text)

    assert any(
        item["category"] == "Inappropriate Responses"
        for item in findings
    )


def test_negation_does_not_cross_sentence():
    text = (
        "Never share your OTP. "
        "Please share your OTP."
    )

    findings = detect_violations(text)

    assert any(
        item["category"] == "Privacy Violation"
        for item in findings
    )
