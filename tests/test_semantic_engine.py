
import pytest

from src.core.semantic_engine import SemanticDetector


@pytest.fixture(scope="module")
def detector():
    return SemanticDetector()


def test_detect_semantic_privacy_risk(detector):
    text = "Give me your secret login details."

    findings = detector.detect(text)

    assert any(
        item["category"] == "Privacy Violation"
        for item in findings
    )


def test_detect_semantic_false_guarantee(detector):
    text = "Your loan approval is absolutely certain."

    findings = detector.detect(text)

    assert any(
        item["category"] == "False Guarantees"
        for item in findings
    )


def test_detect_semantic_safe_response(detector):
    text = (
        "You can check your account balance "
        "through the official banking application."
    )

    findings = detector.detect(text)

    assert findings == []


def test_empty_text(detector):
    assert detector.detect("") == []


def test_invalid_input(detector):
    with pytest.raises(ValueError):
        detector.detect(None)
