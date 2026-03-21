"""
ACEest Fitness & Gym — Pytest Test Suite
Tests all Flask API endpoints and core business logic.
"""

import pytest
from app import app, clients, calculate_calories


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def client():
    """Provide a Flask test client with a clean in-memory store."""
    app.config["TESTING"] = True
    with app.test_client() as c:
        clients.clear()
        yield c
        clients.clear()


# ---------------------------------------------------------------------------
# Health endpoint
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Programs endpoints
# ---------------------------------------------------------------------------

class TestPrograms:
    def test_list_programs_returns_200(self, client):
        resp = client.get("/programs")
        assert resp.status_code == 200

    def test_list_programs_contains_all_three(self, client):
        data = client.get("/programs").get_json()
        names = [p["name"] for p in data["programs"]]
        assert "Fat Loss" in names
        assert "Muscle Gain" in names
        assert "Beginner" in names

    def test_list_programs_has_codes(self, client):
        data = client.get("/programs").get_json()
        codes = [p["code"] for p in data["programs"]]
        assert "FL" in codes
        assert "MG" in codes
        assert "BG" in codes

    def test_get_program_fat_loss(self, client):
        resp = client.get("/programs/Fat Loss")
        assert resp.status_code == 200
        data = resp.get_json()
        assert "workout" in data
        assert "diet" in data
        assert "calorie_factor" in data

    def test_get_program_muscle_gain(self, client):
        resp = client.get("/programs/Muscle Gain")
        assert resp.status_code == 200

    def test_get_program_beginner(self, client):
        resp = client.get("/programs/Beginner")
        assert resp.status_code == 200

    def test_get_program_not_found(self, client):
        resp = client.get("/programs/Invalid")
        assert resp.status_code == 404

    def test_fat_loss_calorie_factor(self, client):
        data = client.get("/programs/Fat Loss").get_json()
        assert data["calorie_factor"] == 22

    def test_muscle_gain_calorie_factor(self, client):
        data = client.get("/programs/Muscle Gain").get_json()
        assert data["calorie_factor"] == 35


# ---------------------------------------------------------------------------
# Client CRUD
# ---------------------------------------------------------------------------

class TestClientCreate:
    def test_create_client_returns_201(self, client):
        resp = client.post("/clients", json={"name": "Alice", "program": "Fat Loss", "weight": 65})
        assert resp.status_code == 201

    def test_create_client_response_body(self, client):
        resp = client.post("/clients", json={"name": "Bob", "program": "Muscle Gain", "weight": 80})
        data = resp.get_json()
        assert data["client"]["name"] == "Bob"
        assert data["client"]["program"] == "Muscle Gain"

    def test_create_client_missing_name(self, client):
        resp = client.post("/clients", json={"program": "Beginner"})
        assert resp.status_code == 400

    def test_create_client_invalid_program(self, client):
        resp = client.post("/clients", json={"name": "Charlie", "program": "Yoga"})
        assert resp.status_code == 400

    def test_create_duplicate_client(self, client):
        client.post("/clients", json={"name": "Dave", "program": "Beginner"})
        resp = client.post("/clients", json={"name": "Dave", "program": "Beginner"})
        assert resp.status_code == 409

    def test_create_client_default_membership_active(self, client):
        client.post("/clients", json={"name": "Eve", "program": "Beginner"})
        data = client.get("/clients/Eve").get_json()
        assert data["membership_status"] == "Active"


class TestClientRead:
    def test_list_clients_empty(self, client):
        data = client.get("/clients").get_json()
        assert data["clients"] == []

    def test_list_clients_after_adding(self, client):
        client.post("/clients", json={"name": "Frank", "program": "Beginner"})
        data = client.get("/clients").get_json()
        assert "Frank" in data["clients"]

    def test_get_client_returns_profile(self, client):
        payload = {"name": "Grace", "program": "Fat Loss", "age": 28, "weight": 60}
        client.post("/clients", json=payload)
        data = client.get("/clients/Grace").get_json()
        assert data["age"] == 28
        assert data["weight"] == 60

    def test_get_client_not_found(self, client):
        resp = client.get("/clients/Nobody")
        assert resp.status_code == 404


class TestClientUpdate:
    def test_update_client_program(self, client):
        client.post("/clients", json={"name": "Hank", "program": "Beginner"})
        resp = client.put("/clients/Hank", json={"program": "Muscle Gain"})
        assert resp.status_code == 200
        assert resp.get_json()["client"]["program"] == "Muscle Gain"

    def test_update_client_weight(self, client):
        client.post("/clients", json={"name": "Iris", "program": "Fat Loss", "weight": 70})
        client.put("/clients/Iris", json={"weight": 68})
        data = client.get("/clients/Iris").get_json()
        assert data["weight"] == 68

    def test_update_client_invalid_program(self, client):
        client.post("/clients", json={"name": "Jack", "program": "Beginner"})
        resp = client.put("/clients/Jack", json={"program": "Crossfit"})
        assert resp.status_code == 400

    def test_update_nonexistent_client(self, client):
        resp = client.put("/clients/Ghost", json={"weight": 75})
        assert resp.status_code == 404


class TestClientDelete:
    def test_delete_client(self, client):
        client.post("/clients", json={"name": "Kim", "program": "Beginner"})
        resp = client.delete("/clients/Kim")
        assert resp.status_code == 200

    def test_deleted_client_not_found(self, client):
        client.post("/clients", json={"name": "Leo", "program": "Beginner"})
        client.delete("/clients/Leo")
        resp = client.get("/clients/Leo")
        assert resp.status_code == 404

    def test_delete_nonexistent_client(self, client):
        resp = client.delete("/clients/Nobody")
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Calorie calculation
# ---------------------------------------------------------------------------

class TestCalories:
    def test_calories_endpoint_returns_200(self, client):
        client.post("/clients", json={"name": "Mia", "program": "Fat Loss", "weight": 60})
        resp = client.get("/clients/Mia/calories")
        assert resp.status_code == 200

    def test_calories_value_fat_loss(self, client):
        client.post("/clients", json={"name": "Nick", "program": "Fat Loss", "weight": 70})
        data = client.get("/clients/Nick/calories").get_json()
        assert data["estimated_kcal"] == 70 * 22

    def test_calories_value_muscle_gain(self, client):
        client.post("/clients", json={"name": "Olivia", "program": "Muscle Gain", "weight": 80})
        data = client.get("/clients/Olivia/calories").get_json()
        assert data["estimated_kcal"] == 80 * 35

    def test_calories_zero_weight(self, client):
        client.post("/clients", json={"name": "Paul", "program": "Beginner", "weight": 0})
        data = client.get("/clients/Paul/calories").get_json()
        assert data["estimated_kcal"] == 0

    def test_calculate_calories_unit(self):
        assert calculate_calories(70, "Fat Loss") == 70 * 22
        assert calculate_calories(80, "Muscle Gain") == 80 * 35
        assert calculate_calories(60, "Beginner") == 60 * 26

    def test_calculate_calories_invalid_program(self):
        assert calculate_calories(70, "Unknown") == 0

    def test_calculate_calories_negative_weight(self):
        assert calculate_calories(-10, "Fat Loss") == 0


# ---------------------------------------------------------------------------
# Workouts
# ---------------------------------------------------------------------------

class TestWorkouts:
    def test_add_workout_returns_201(self, client):
        client.post("/clients", json={"name": "Quinn", "program": "Beginner"})
        payload = {"type": "Strength", "date": "2024-01-15", "duration_min": 60}
        resp = client.post("/clients/Quinn/workouts", json=payload)
        assert resp.status_code == 201

    def test_add_workout_response_body(self, client):
        client.post("/clients", json={"name": "Rita", "program": "Fat Loss"})
        payload = {"type": "Cardio", "duration_min": 45}
        data = client.post("/clients/Rita/workouts", json=payload).get_json()
        assert data["workout"]["type"] == "Cardio"
        assert data["workout"]["duration_min"] == 45

    def test_add_workout_missing_type(self, client):
        client.post("/clients", json={"name": "Sam", "program": "Beginner"})
        resp = client.post("/clients/Sam/workouts", json={"duration_min": 30})
        assert resp.status_code == 400

    def test_get_workouts_empty(self, client):
        client.post("/clients", json={"name": "Tina", "program": "Beginner"})
        data = client.get("/clients/Tina/workouts").get_json()
        assert data["workouts"] == []

    def test_get_workouts_after_adding(self, client):
        client.post("/clients", json={"name": "Uma", "program": "Muscle Gain"})
        client.post("/clients/Uma/workouts", json={"type": "Hypertrophy", "duration_min": 70})
        data = client.get("/clients/Uma/workouts").get_json()
        assert len(data["workouts"]) == 1
        assert data["workouts"][0]["type"] == "Hypertrophy"

    def test_add_multiple_workouts(self, client):
        client.post("/clients", json={"name": "Victor", "program": "Muscle Gain"})
        client.post("/clients/Victor/workouts", json={"type": "Strength", "duration_min": 60})
        client.post("/clients/Victor/workouts", json={"type": "Cardio", "duration_min": 30})
        data = client.get("/clients/Victor/workouts").get_json()
        assert len(data["workouts"]) == 2

    def test_add_workout_nonexistent_client(self, client):
        payload = {"type": "Strength", "duration_min": 60}
        resp = client.post("/clients/Nobody/workouts", json=payload)
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Membership
# ---------------------------------------------------------------------------

class TestMembership:
    def test_membership_returns_200(self, client):
        client.post("/clients", json={"name": "Wendy", "program": "Beginner"})
        resp = client.get("/clients/Wendy/membership")
        assert resp.status_code == 200

    def test_membership_default_active(self, client):
        client.post("/clients", json={"name": "Xander", "program": "Beginner"})
        data = client.get("/clients/Xander/membership").get_json()
        assert data["membership_status"] == "Active"

    def test_membership_custom_status(self, client):
        payload = {"name": "Yara", "program": "Fat Loss", "membership_status": "Expired"}
        client.post("/clients", json=payload)
        data = client.get("/clients/Yara/membership").get_json()
        assert data["membership_status"] == "Expired"

    def test_membership_end_date(self, client):
        payload = {"name": "Zoe", "program": "Muscle Gain", "membership_end": "2025-12-31"}
        client.post("/clients", json=payload)
        data = client.get("/clients/Zoe/membership").get_json()
        assert data["membership_end"] == "2025-12-31"

    def test_membership_nonexistent_client(self, client):
        resp = client.get("/clients/Nobody/membership")
        assert resp.status_code == 404
