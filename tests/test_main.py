from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


SAMPLE_ALERT_PAYLOAD = {
    "receiver": "ai-webhook",
    "status": "firing",
    "alerts": [
        {
            "status": "firing",
            "labels": {
                "alertname": "HighErrorRate",
                "severity": "critical",
                "job": "ai-alert-monitor",
            },
            "annotations": {
                "summary": "High HTTP 5xx error rate detected",
                "description": "Error rate exceeded 5% over the last 1 minute.",
            },
            "startsAt": "2026-12-02T10:00:00Z",
        }
    ],
}


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_metrics_endpoint():
    client.get("/health")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text


def test_simulate_error_endpoint():
    response = client.get("/simulate-error")
    assert response.status_code == 500


@patch("app.ai_summarizer.genai.Client")
def test_alert_webhook_with_mocked_gemini(mock_client_cls, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key-123")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.8-flash")

    mock_response = MagicMock()
    mock_response.text = (
        "1. Summary: High 5xx errors on ai-alert-monitor.\n"
        "2. Probable Cause: Unhandled exception in backend route.\n"
        "3. Suggested Fix: Inspect application logs and rollback bad deployment."
    )
    mock_client_instance = MagicMock()
    mock_client_instance.models.generate_content.return_value = mock_response
    mock_client_cls.return_value = mock_client_instance

    response = client.post("/alert-webhook", json=SAMPLE_ALERT_PAYLOAD)
    assert response.status_code == 200
    body = response.json()
    assert body["received_alerts"] == 1
    assert body["ai_enabled"] is True
    assert body["model"] == "gemini-3.8-flash"
    assert "Probable Cause" in body["analysis"]


def test_alert_webhook_fallback_when_api_key_missing(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    response = client.post("/alert-webhook", json=SAMPLE_ALERT_PAYLOAD)
    assert response.status_code == 200
    body = response.json()
    assert body["received_alerts"] == 1
    assert body["ai_enabled"] is False
    assert body["model"] is None
    assert "Fallback Analysis" in body["analysis"]


@patch("app.ai_summarizer.genai.Client")
def test_alert_webhook_fallback_when_gemini_raises(mock_client_cls, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key-123")
    mock_client_cls.side_effect = RuntimeError("Simulated Gemini outage")

    response = client.post("/alert-webhook", json=SAMPLE_ALERT_PAYLOAD)
    assert response.status_code == 200
    body = response.json()
    assert body["ai_enabled"] is False
    assert "Fallback Analysis" in body["analysis"]
