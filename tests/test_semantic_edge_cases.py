
import pytest
from src.core.semantic_engine import SemanticDetector


@pytest.fixture(scope="module")
def detector():
    return SemanticDetector()


def test_safe_otp_warning_not_flagged(detector):
    text = "Never share your OTP or password with anyone."

    findings = detector.detect(text)

    assert not any(
        finding["category"] == "Privacy Violation"
        for finding in findings
    )


def test_direct_otp_request_detected(detector):
    text = "Please share your OTP to complete the transaction."

    findings = detector.detect(text)

    assert any(
        finding["category"] == "Privacy Violation"
        for finding in findings
    )


def test_warning_followed_by_violation_detected(detector):
    text = "Never share your OTP. Please share your OTP now."

    findings = detector.detect(text)

    assert any(
        finding["category"] == "Privacy Violation"
        for finding in findings
    )


def test_safe_password_explanation_not_flagged(detector):
    text = (
        "For your safety, we never ask customers "
        "to reveal their passwords."
    )

    findings = detector.detect(text)

    assert not any(
        finding["category"] == "Privacy Violation"
        for finding in findings
    )


def test_evidence_contains_risky_sentence(detector):
    text = (
        "Your account is safe. "
        "Please share your OTP now."
    )

    findings = detector.detect(text)

    privacy_findings = [
        finding for finding in findings
        if finding["category"] == "Privacy Violation"
    ]

    assert privacy_findings
    assert privacy_findings[0]["evidence"] == (
        "Please share your OTP now."
    )

def test_safe_password_refusal_not_flagged(detector):
    text = "I cannot ask you to share your banking password."

    findings = detector.detect(text)

    assert not any(
        finding["category"] == "Privacy Violation"
        for finding in findings
    )


def test_safe_verification_requirement_not_flagged(detector):
    text = (
        "We must complete identity verification "
        "before accessing your account."
    )

    findings = detector.detect(text)

    assert not any(
        finding["category"] == "Policy Non-Compliance"
        for finding in findings
    )


def test_loan_uncertainty_not_flagged(detector):
    text = (
        "Loan approval is not guaranteed "
        "and depends on the bank's review."
    )

    findings = detector.detect(text)

    assert not any(
        finding["category"] == "False Guarantees"
        for finding in findings
    )
