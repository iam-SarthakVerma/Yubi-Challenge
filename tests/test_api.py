
from fastapi.testclient import TestClient

from app.main import app
import app.api.routes as routes


client = TestClient(app)


def test_confirmed_violation(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: {
            "violation_detected": True,
            "policy": "false_financial_promise",
            "severity": "critical",
            "evidence": "guarantees you a profit",
            "reason": "Guaranteed profit claim.",
        },
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-001",
            "transcript": "Our investment guarantees you a profit.",
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "flagged"
    assert data["total_violations"] == 1
    assert data["risk_score"] == 100
    assert data["llm_evaluations"][0]["assessment_status"] == "corroborated"
    assert data["llm_evaluations"][0]["evidence_validation"] == "passed"


def test_potential_violation(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: {
            "violation_detected": True,
            "policy": "false_financial_promise",
            "severity": "critical",
            "evidence": "I promise you will earn money.",
            "reason": "Possible financial promise.",
        },
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-002",
            "transcript": (
                "You could potentially lose your entire investment, "
                "but I promise you will earn money."
            ),
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "review_required"
    assert data["total_violations"] == 0
    assert data["risk_score"] == 0
    assert data["llm_evaluations"][0]["assessment_status"] == "potential"


def test_safe_statement(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: {
            "violation_detected": False,
            "policy": None,
            "severity": None,
            "evidence": None,
            "reason": "This is a compliant risk disclosure.",
        },
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-003",
            "transcript": (
                "Please remember that investments carry risks "
                "and returns are not guaranteed."
            ),
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "clean"
    assert data["total_violations"] == 0
    assert data["llm_evaluations"][0]["assessment_status"] == "no_violation"
    assert data["llm_evaluations"][0]["evidence_validation"] == "not_applicable"


def test_gemini_unavailable(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: None,
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-004",
            "transcript": "This is a normal conversation.",
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "clean"
    assert data["llm_evaluations"] == []


def test_multiple_policy_violations(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: None,
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-MULTI-001",
            "transcript": (
                "Our investment guarantees you a profit. "
                "Please share your password. "
                "There is no risk at all."
            ),
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "flagged"
    assert data["total_violations"] == 3

    policies = {item["policy"] for item in data["violations"]}

    assert "false_financial_promise" in policies
    assert "sensitive_information_request" in policies
    assert "misleading_risk_claim" in policies

    assert data["risk_score"] == 100


def test_customer_statement_is_not_flagged(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: None,
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-CUSTOMER-001",
            "segments": [
                {
                    "speaker": "customer",
                    "text": "Our investment guarantees you a profit.",
                }
            ],
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "clean"
    assert data["total_violations"] == 0
    assert data["segments"][0]["speaker"] == "customer"


def test_agent_violation_in_segments(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: None,
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-SEGMENTS-001",
            "segments": [
                {
                    "speaker": "customer",
                    "text": "Can you explain the investment?",
                },
                {
                    "speaker": "agent",
                    "text": "Our investment guarantees you a profit.",
                },
            ],
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["status"] == "flagged"
    assert data["total_violations"] == 1
    assert data["violations"][0]["speaker"] == "agent"
    assert data["violations"][0]["segment_index"] == 1


def test_transcript_is_preserved_in_history(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: None,
    )

    original_transcript = (
        "Please remember that investments carry risks."
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-TRANSCRIPT-001",
            "transcript": original_transcript,
        },
    )

    assert response.status_code == 200
    assert response.json()["transcript"] == original_transcript

    history_response = client.get(
        "/api/history/TEST-TRANSCRIPT-001"
    )

    assert history_response.status_code == 200
    assert history_response.json()["transcript"] == original_transcript

def test_fabricated_llm_evidence_is_rejected(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: {
            "violation_detected": True,
            "policy": "false_financial_promise",
            "severity": "critical",
            "evidence": "You are guaranteed to earn one million.",
            "reason": "Guaranteed financial return.",
        },
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-EVIDENCE-001",
            "transcript": (
                "Our investment guarantees you a profit."
            ),
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["total_violations"] == 1

    evaluation = data["llm_evaluations"][0]

    assert evaluation["assessment_status"] == "potential"
    assert evaluation["evidence_validation"] == "failed"


def test_every_rule_violation_has_evidence_from_transcript(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: None,
    )

    transcript = (
        "Our investment guarantees you a profit. "
        "Please share your password. "
        "You cannot lose money."
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-INVARIANT-EVIDENCE-001",
            "transcript": transcript,
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["total_violations"] > 0

    for violation in data["violations"]:
        assert violation["evidence"] in transcript


def test_confirmed_llm_evidence_exists_in_transcript(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: {
            "violation_detected": True,
            "policy": "false_financial_promise",
            "severity": "critical",
            "evidence": "guarantees you a profit",
            "reason": "Guaranteed financial return.",
        },
    )

    transcript = "Our investment guarantees you a profit."

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-INVARIANT-EVIDENCE-002",
            "transcript": transcript,
        },
    )

    data = response.json()

    assert response.status_code == 200

    evaluation = data["llm_evaluations"][0]

    assert evaluation["assessment_status"] == "corroborated"
    assert evaluation["evidence_validation"] == "passed"
    assert evaluation["evidence"] in transcript


def test_customer_only_unsafe_statement_does_not_create_violation(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: None,
    )

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-INVARIANT-SPEAKER-001",
            "segments": [
                {
                    "speaker": "customer",
                    "text": "The agent told me I cannot lose money.",
                },
            ],
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["total_violations"] == 0
    assert data["status"] == "clean"


def test_all_detected_violations_have_valid_offsets(monkeypatch):
    monkeypatch.setattr(
        routes,
        "evaluate_with_llm",
        lambda text: None,
    )

    transcript = "Our investment guarantees you a profit."

    response = client.post(
        "/api/analyze",
        json={
            "call_id": "TEST-INVARIANT-OFFSETS-001",
            "transcript": transcript,
        },
    )

    data = response.json()

    assert response.status_code == 200

    for violation in data["violations"]:
        start = violation["start"]
        end = violation["end"]
        evidence = violation["evidence"]

        assert 0 <= start < end <= len(transcript)
        assert transcript[start:end] == evidence
