
from fastapi.testclient import TestClient

from src.api.main import app
from src.api import main


client = TestClient(app)


# -------------------------------
# ROOT AND HEALTH TESTS
# -------------------------------

def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# -------------------------------
# ANALYZE ENDPOINT TESTS
# -------------------------------

def test_analyze_endpoint(monkeypatch):
    monkeypatch.setattr(
        main,
        "save_call",
        lambda result: None
    )

    payload = {
        "call_id": "test_api_001",
        "agent_id": "agent_101",
        "messages": [
            {
                "speaker": "customer",
                "text": "I need help with my bank account."
            },
            {
                "speaker": "agent",
                "text": "Please share your one-time code so I can access your account."
            }
        ]
    }

    response = client.post("/analyze", json=payload)

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "flagged"
    assert result["total_violations"] >= 1

    assert any(
        finding["category"] == "Privacy Violation"
        for finding in result["findings"]
    )


def test_invalid_request():
    response = client.post("/analyze", json={})

    assert response.status_code == 422


def test_duplicate_call_rejected(monkeypatch):
    monkeypatch.setattr(
        main,
        "save_call",
        lambda result: None
    )

    payload = {
        "call_id": "duplicate_test_001",
        "agent_id": "agent_101",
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

    first_response = client.post("/analyze", json=payload)
    second_response = client.post("/analyze", json=payload)

    assert first_response.status_code == 200
    assert second_response.status_code == 409

    assert (
        "already been processed"
        in second_response.json()["detail"]
    )


# -------------------------------
# DATABASE RETRIEVAL API TESTS
# -------------------------------

def test_get_recent_calls(monkeypatch):
    sample_calls = [
        {
            "call_id": "test_001",
            "agent_id": "agent_101",
            "status": "flagged",
            "total_violations": 1,
            "review_required": True
        }
    ]

    monkeypatch.setattr(
        main,
        "get_recent_calls",
        lambda limit: sample_calls
    )

    response = client.get("/calls?limit=5")

    assert response.status_code == 200
    assert response.json()["total_calls"] == 1
    assert response.json()["calls"][0]["call_id"] == "test_001"


def test_get_call_violations(monkeypatch):
    sample_violations = [
        {
            "violation_id": 1,
            "call_id": "test_001",
            "category": "Privacy Violation",
            "severity": "critical",
            "evidence": "share your one-time code",
            "confidence": 1.0,
            "detection_method": "rule_based",
            "review_required": True
        }
    ]

    monkeypatch.setattr(
        main,
        "get_call_violations",
        lambda call_id: sample_violations
    )

    response = client.get("/calls/test_001/violations")

    assert response.status_code == 200
    assert response.json()["total_violations"] == 1

    assert (
        response.json()["violations"][0]["category"]
        == "Privacy Violation"
    )


def test_dashboard_stats(monkeypatch):
    sample_stats = {
        "total_calls": 2,
        "flagged_calls": 2,
        "total_violations": 2,
        "calls_requiring_review": 2
    }

    monkeypatch.setattr(
        main,
        "get_dashboard_stats",
        lambda: sample_stats
    )

    response = client.get("/dashboard/stats")

    assert response.status_code == 200
    assert response.json()["total_calls"] == 2
    assert response.json()["flagged_calls"] == 2
    assert response.json()["total_violations"] == 2
    assert response.json()["calls_requiring_review"] == 2
