"""Tests for client CRUD endpoints and calorie calculation."""


class TestCreateClient:
    def test_returns_201(self, client):
        resp = client.post("/clients", json={"name": "Alice", "program": "Fat Loss", "weight": 65})
        assert resp.status_code == 201

    def test_response_body(self, client):
        data = client.post(
            "/clients", json={"name": "Bob", "program": "Muscle Gain", "weight": 80}
        ).get_json()
        assert data["client"]["name"] == "Bob"
        assert data["client"]["program"] == "Muscle Gain"

    def test_missing_name_returns_400(self, client):
        assert client.post("/clients", json={"program": "Beginner"}).status_code == 400

    def test_invalid_program_returns_400(self, client):
        resp = client.post("/clients", json={"name": "Charlie", "program": "Yoga"})
        assert resp.status_code == 400

    def test_duplicate_returns_409(self, client):
        client.post("/clients", json={"name": "Dave", "program": "Beginner"})
        resp = client.post("/clients", json={"name": "Dave", "program": "Beginner"})
        assert resp.status_code == 409

    def test_default_membership_active(self, client):
        client.post("/clients", json={"name": "Eve", "program": "Beginner"})
        assert client.get("/clients/Eve").get_json()["membership_status"] == "Active"


class TestReadClients:
    def test_list_empty(self, client):
        assert client.get("/clients").get_json()["clients"] == []

    def test_list_after_adding(self, client):
        client.post("/clients", json={"name": "Frank", "program": "Beginner"})
        assert "Frank" in client.get("/clients").get_json()["clients"]

    def test_get_profile(self, client):
        payload = {"name": "Grace", "program": "Fat Loss", "age": 28, "weight": 60}
        client.post("/clients", json=payload)
        data = client.get("/clients/Grace").get_json()
        assert data["age"] == 28
        assert data["weight"] == 60

    def test_get_nonexistent_returns_404(self, client):
        assert client.get("/clients/Nobody").status_code == 404


class TestUpdateClient:
    def test_update_program(self, client):
        client.post("/clients", json={"name": "Hank", "program": "Beginner"})
        resp = client.put("/clients/Hank", json={"program": "Muscle Gain"})
        assert resp.status_code == 200
        assert resp.get_json()["client"]["program"] == "Muscle Gain"

    def test_update_weight(self, client):
        client.post("/clients", json={"name": "Iris", "program": "Fat Loss", "weight": 70})
        client.put("/clients/Iris", json={"weight": 68})
        assert client.get("/clients/Iris").get_json()["weight"] == 68

    def test_invalid_program_returns_400(self, client):
        client.post("/clients", json={"name": "Jack", "program": "Beginner"})
        assert client.put("/clients/Jack", json={"program": "Crossfit"}).status_code == 400

    def test_nonexistent_returns_404(self, client):
        assert client.put("/clients/Ghost", json={"weight": 75}).status_code == 404


class TestDeleteClient:
    def test_delete_returns_200(self, client):
        client.post("/clients", json={"name": "Kim", "program": "Beginner"})
        assert client.delete("/clients/Kim").status_code == 200

    def test_deleted_client_not_found(self, client):
        client.post("/clients", json={"name": "Leo", "program": "Beginner"})
        client.delete("/clients/Leo")
        assert client.get("/clients/Leo").status_code == 404

    def test_delete_nonexistent_returns_404(self, client):
        assert client.delete("/clients/Nobody").status_code == 404


class TestCalories:
    def test_calories_returns_200(self, client):
        client.post("/clients", json={"name": "Mia", "program": "Fat Loss", "weight": 60})
        assert client.get("/clients/Mia/calories").status_code == 200

    def test_fat_loss_value(self, client):
        client.post("/clients", json={"name": "Nick", "program": "Fat Loss", "weight": 70})
        assert client.get("/clients/Nick/calories").get_json()["estimated_kcal"] == 70 * 22

    def test_muscle_gain_value(self, client):
        client.post("/clients", json={"name": "Olivia", "program": "Muscle Gain", "weight": 80})
        assert client.get("/clients/Olivia/calories").get_json()["estimated_kcal"] == 80 * 35

    def test_zero_weight(self, client):
        client.post("/clients", json={"name": "Paul", "program": "Beginner", "weight": 0})
        assert client.get("/clients/Paul/calories").get_json()["estimated_kcal"] == 0
