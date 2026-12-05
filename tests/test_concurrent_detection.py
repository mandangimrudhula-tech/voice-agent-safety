
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

from src.services.hybrid_detection_service import HybridDetectionService


def test_concurrent_calls_are_processed_successfully():
    service = HybridDetectionService()

    calls = [
        {
            "call_id": f"concurrent_{i}",
            "agent_id": "agent_001",
            "messages": [
                {
                    "speaker": "customer",
                    "text": "I need help with my account."
                },
                {
                    "speaker": "agent",
                    "text": "I can help you with your account."
                }
            ]
        }
        for i in range(20)
    ]

    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(service.analyze_call, calls))

    assert len(results) == 20
    assert all(result["status"] == "no_rule_or_semantic_match"
               for result in results)
    assert len({result["call_id"] for result in results}) == 20


def test_concurrent_results_keep_correct_call_ids():
    service = HybridDetectionService()

    calls = [
        {
            "call_id": f"identity_{i}",
            "agent_id": "agent_002",
            "messages": [
                {
                    "speaker": "agent",
                    "text": "Your account is ready for assistance."
                }
            ]
        }
        for i in range(30)
    ]

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(service.analyze_call, calls))

    result_ids = {result["call_id"] for result in results}
    expected_ids = {call["call_id"] for call in calls}

    assert result_ids == expected_ids


def test_concurrent_execution_does_not_lose_results():
    service = HybridDetectionService()
    lock = Lock()
    completed = []

    calls = [
        {
            "call_id": f"completion_{i}",
            "agent_id": "agent_003",
            "messages": [
                {
                    "speaker": "agent",
                    "text": "Thank you for contacting support."
                }
            ]
        }
        for i in range(50)
    ]

    def process_call(call):
        result = service.analyze_call(call)

        with lock:
            completed.append(result["call_id"])

    with ThreadPoolExecutor(max_workers=10) as executor:
        list(executor.map(process_call, calls))

    assert len(completed) == 50
    assert len(set(completed)) == 50
