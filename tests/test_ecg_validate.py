from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_ecg_validate_accept():
    response = client.post(
        "/ecg/validate",
        json={
            "lead_count": 12,
            "sampling_rate_hz": 500,
            "signal_samples": 2500,
            "model_confidence": 0.95,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"verdict": "accept", "reason": None}


def test_ecg_validate_accept_on_confidence_threshold():
    response = client.post(
        "/ecg/validate",
        json={
            "lead_count": 12,
            "sampling_rate_hz": 500,
            "signal_samples": 2500,
            "model_confidence": 0.80,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"verdict": "accept", "reason": None}


def test_ecg_validate_accept_on_min_signal_length():
    response = client.post(
        "/ecg/validate",
        json={
            "lead_count": 12,
            "sampling_rate_hz": 500,
            "signal_samples": 2500,
            "model_confidence": 0.90,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"verdict": "accept", "reason": None}


def test_ecg_validate_needs_human_review_for_low_confidence():
    response = client.post(
        "/ecg/validate",
        json={
            "lead_count": 12,
            "sampling_rate_hz": 500,
            "signal_samples": 2500,
            "model_confidence": 0.50,
        },
    )
    assert response.status_code == 200
    assert response.json() == {
        "verdict": "needs_human_review",
        "reason": "model_confidence_below_threshold",
    }


def test_ecg_validate_rejects_lead_count_before_confidence():
    response = client.post(
        "/ecg/validate",
        json={
            "lead_count": 8,
            "sampling_rate_hz": 500,
            "signal_samples": 2500,
            "model_confidence": 0.10,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"verdict": "reject", "reason": "lead_count_must_be_12"}


def test_ecg_validate_rejects_unsupported_sampling_rate():
    response = client.post(
        "/ecg/validate",
        json={
            "lead_count": 12,
            "sampling_rate_hz": 300,
            "signal_samples": 2500,
            "model_confidence": 0.90,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"verdict": "reject", "reason": "unsupported_sampling_rate_hz"}


def test_ecg_validate_rejects_short_signal():
    response = client.post(
        "/ecg/validate",
        json={
            "lead_count": 12,
            "sampling_rate_hz": 500,
            "signal_samples": 2000,
            "model_confidence": 0.90,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"verdict": "reject", "reason": "signal_samples_too_short"}
