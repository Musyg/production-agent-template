from fastapi.testclient import TestClient

from agent_template.main import create_app
from agent_template.settings import Settings


def _client() -> TestClient:
    settings = Settings(name="test-agent", autonomous_enabled=False)
    return TestClient(create_app(settings))


def test_health_ok():
    with _client() as client:
        r = client.get("/health")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ok"
        assert body["agent"] == "test-agent"


def test_metrics_endpoint():
    with _client() as client:
        r = client.get("/metrics")
        assert r.status_code == 200
        assert "text/plain" in r.headers["content-type"]


def test_process_increments_metric():
    with _client() as client:
        r = client.post("/process", json={"a": 1, "b": 2})
        assert r.status_code == 200
        assert r.json()["status"] == "processed"
        dash = client.get("/dashboard").json()
        assert dash["metrics"]["counters"]["agent_process_requests_total"] == 1.0
