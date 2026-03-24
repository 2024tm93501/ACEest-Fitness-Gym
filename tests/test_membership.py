"""Tests for membership status endpoint."""


class TestMembership:
    def test_returns_200(self, client):
        client.post("/clients", json={"name": "Wendy", "program": "Beginner"})
        assert client.get("/clients/Wendy/membership").status_code == 200

    def test_default_active(self, client):
        client.post("/clients", json={"name": "Xander", "program": "Beginner"})
        assert client.get("/clients/Xander/membership").get_json()["membership_status"] == "Active"

    def test_custom_status(self, client):
        client.post("/clients", json={
            "name": "Yara", "program": "Fat Loss", "membership_status": "Expired"
        })
        assert client.get("/clients/Yara/membership").get_json()["membership_status"] == "Expired"

    def test_end_date(self, client):
        client.post("/clients", json={
            "name": "Zoe", "program": "Muscle Gain", "membership_end": "2026-12-31"
        })
        assert client.get("/clients/Zoe/membership").get_json()["membership_end"] == "2026-12-31"

    def test_nonexistent_returns_404(self, client):
        assert client.get("/clients/Nobody/membership").status_code == 404
