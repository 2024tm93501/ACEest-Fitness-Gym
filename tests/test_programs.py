"""Tests for /programs endpoints."""


class TestListPrograms:
    def test_returns_200(self, client):
        assert client.get("/programs").status_code == 200

    def test_contains_all_three(self, client):
        names = [p["name"] for p in client.get("/programs").get_json()["programs"]]
        assert "Fat Loss" in names
        assert "Muscle Gain" in names
        assert "Beginner" in names

    def test_has_codes(self, client):
        codes = [p["code"] for p in client.get("/programs").get_json()["programs"]]
        assert "FL" in codes
        assert "MG" in codes
        assert "BG" in codes


class TestGetProgram:
    def test_fat_loss_returns_200(self, client):
        assert client.get("/programs/Fat Loss").status_code == 200

    def test_muscle_gain_returns_200(self, client):
        assert client.get("/programs/Muscle Gain").status_code == 200

    def test_beginner_returns_200(self, client):
        assert client.get("/programs/Beginner").status_code == 200

    def test_has_workout_and_diet(self, client):
        data = client.get("/programs/Fat Loss").get_json()
        assert "workout" in data
        assert "diet" in data

    def test_fat_loss_calorie_factor(self, client):
        assert client.get("/programs/Fat Loss").get_json()["calorie_factor"] == 22

    def test_muscle_gain_calorie_factor(self, client):
        assert client.get("/programs/Muscle Gain").get_json()["calorie_factor"] == 35

    def test_invalid_program_returns_404(self, client):
        assert client.get("/programs/Invalid").status_code == 404
