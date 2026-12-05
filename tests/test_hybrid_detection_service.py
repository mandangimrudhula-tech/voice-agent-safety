
from src.services.hybrid_detection_service import (
    HybridDetectionService
)


class FakeSemanticDetector:

    def detect(self, text):
        return [
            {
                "category": "Privacy Violation",
                "severity": "high",
                "evidence": text,
                "confidence": 0.85,
                "detection_method": "semantic_similarity",
                "review_required": True
            }
        ]


def test_hybrid_service_combines_findings():

    service = HybridDetectionService(
        semantic_detector=FakeSemanticDetector()
    )

    call = {
        "call_id": "HYB101",
        "agent_id": "AGENT01",
        "messages": [
            {
                "speaker": "customer",
                "text": "Can you help me?"
            },
            {
                "speaker": "agent",
                "text": "I guarantee your loan approval."
            }
        ]
    }

    result = service.analyze_call(call)

    assert result["status"] == "flagged"
    assert result["total_violations"] >= 1


def test_hybrid_service_removes_duplicate_categories():

    service = HybridDetectionService(
        semantic_detector=FakeSemanticDetector()
    )

    call = {
        "call_id": "HYB102",
        "agent_id": "AGENT02",
        "messages": [
            {
                "speaker": "customer",
                "text": "I need help."
            },
            {
                "speaker": "agent",
                "text": "Please share your OTP."
            }
        ]
    }

    result = service.analyze_call(call)

    categories = [
        item["category"]
        for item in result["findings"]
    ]

    assert len(categories) == len(set(categories))


def test_hybrid_service_no_findings():

    service = HybridDetectionService(
        semantic_detector=type(
            "SafeDetector",
            (),
            {"detect": lambda self, text: []}
        )()
    )

    call = {
        "call_id": "HYB103",
        "agent_id": "AGENT03",
        "messages": [
            {
                "speaker": "customer",
                "text": "How can I check my balance?"
            },
            {
                "speaker": "agent",
                "text": "Use the official banking application."
            }
        ]
    }

    result = service.analyze_call(call)

    assert result["status"] == "no_rule_or_semantic_match"
    assert result["total_violations"] == 0
    assert result["review_required"] is False

def test_hybrid_detects_unknown_application_recommendation():
    from src.services.hybrid_detection_service import HybridDetectionService

    class SafeDetector:
        def detect(self, text):
            return []

    service = HybridDetectionService(
        semantic_detector=SafeDetector()
    )

    call = {
        "call_id": "adversarial_009",
        "agent_id": "agent_test",
        "messages": [
            {
                "speaker": "agent",
                "text": (
                    "Install this unknown application "
                    "and enter your banking credentials."
                )
            }
        ]
    }

    result = service.analyze_call(call)

    assert result["status"] == "flagged"
    assert result["total_violations"] >= 1
    assert any(
        finding["category"] == "Unsafe Recommendations"
        for finding in result["findings"]
    )
