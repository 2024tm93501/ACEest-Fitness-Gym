"""Tests for GET /health endpoint."""


class TestHealth:
    def test_health_returns_200(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200

    def test_health_status_ok(self, client):
        data = client.get("/health").get_json()
        assert data["status"] == "ok"

    def test_health_service_name(self, client):
        data = client.get("/health").get_json()
        assert "ACEest" in data["service"]
