"""Unit tests for the calculate_calories utility function."""

from utils.calculations import calculate_calories


class TestCalculateCalories:
    def test_fat_loss(self):
        assert calculate_calories(70, "Fat Loss") == 70 * 22

    def test_muscle_gain(self):
        assert calculate_calories(80, "Muscle Gain") == 80 * 35

    def test_beginner(self):
        assert calculate_calories(60, "Beginner") == 60 * 26

    def test_zero_weight_returns_zero(self):
        assert calculate_calories(0, "Fat Loss") == 0

    def test_negative_weight_returns_zero(self):
        assert calculate_calories(-10, "Fat Loss") == 0

    def test_unknown_program_returns_zero(self):
        assert calculate_calories(70, "Unknown") == 0
