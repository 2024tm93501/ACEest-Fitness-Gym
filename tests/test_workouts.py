"""Tests for workout logging endpoints."""


class TestAddWorkout:
    def test_returns_201(self, client):
        client.post("/clients", json={"name": "Quinn", "program": "Beginner"})
        payload = {"type": "Strength", "date": "2026-03-20", "duration_min": 60}
        assert client.post("/clients/Quinn/workouts", json=payload).status_code == 201

    def test_response_body(self, client):
        client.post("/clients", json={"name": "Rita", "program": "Fat Loss"})
        data = client.post(
            "/clients/Rita/workouts", json={"type": "Cardio", "duration_min": 45}
        ).get_json()
        assert data["workout"]["type"] == "Cardio"
        assert data["workout"]["duration_min"] == 45

    def test_missing_type_returns_400(self, client):
        client.post("/clients", json={"name": "Sam", "program": "Beginner"})
        assert client.post("/clients/Sam/workouts", json={"duration_min": 30}).status_code == 400

    def test_nonexistent_client_returns_404(self, client):
        payload = {"type": "Strength", "duration_min": 60}
        assert client.post("/clients/Nobody/workouts", json=payload).status_code == 404


class TestGetWorkouts:
    def test_empty_list(self, client):
        client.post("/clients", json={"name": "Tina", "program": "Beginner"})
        assert client.get("/clients/Tina/workouts").get_json()["workouts"] == []

    def test_after_adding(self, client):
        client.post("/clients", json={"name": "Uma", "program": "Muscle Gain"})
        client.post("/clients/Uma/workouts", json={"type": "Hypertrophy", "duration_min": 70})
        workouts = client.get("/clients/Uma/workouts").get_json()["workouts"]
        assert len(workouts) == 1
        assert workouts[0]["type"] == "Hypertrophy"

    def test_multiple_workouts(self, client):
        client.post("/clients", json={"name": "Victor", "program": "Muscle Gain"})
        client.post("/clients/Victor/workouts", json={"type": "Strength", "duration_min": 60})
        client.post("/clients/Victor/workouts", json={"type": "Cardio", "duration_min": 30})
        assert len(client.get("/clients/Victor/workouts").get_json()["workouts"]) == 2
