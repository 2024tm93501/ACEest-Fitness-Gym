import pytest
from business_logic import calculate_bmi, calculate_calories, validate_client_data, generate_program


# ---------------------------------------------------------------------------
# calculate_bmi
# ---------------------------------------------------------------------------

def test_bmi_normal_range():
    result = calculate_bmi(170, 70)
    assert result["bmi"] == pytest.approx(24.22, abs=0.01)
    assert result["category"] == "Normal"
    assert result["risk"] == "Low"


def test_bmi_obese():
    result = calculate_bmi(160, 100)
    assert result["category"] == "Obese"
    assert result["risk"] == "High"


def test_bmi_underweight():
    result = calculate_bmi(180, 55)
    assert result["category"] == "Underweight"


def test_bmi_overweight_boundary():
    result = calculate_bmi(175, 77)
    assert result["category"] == "Overweight"


def test_bmi_zero_height_raises():
    with pytest.raises(ValueError):
        calculate_bmi(0, 70)


def test_bmi_negative_weight_raises():
    with pytest.raises(ValueError):
        calculate_bmi(170, -5)


def test_bmi_two_decimal_places():
    result = calculate_bmi(170, 70)
    assert result["bmi"] == round(result["bmi"], 2)


# ---------------------------------------------------------------------------
# calculate_calories
# ---------------------------------------------------------------------------

def test_calories_fat_loss_3day():
    assert calculate_calories(70, "Fat Loss 3day") == 1540


def test_calories_fat_loss_5day():
    assert calculate_calories(75, "Fat Loss 5day") == 1800


def test_calories_muscle_gain():
    assert calculate_calories(80, "Muscle Gain") == 2800


def test_calories_beginner():
    assert calculate_calories(60, "Beginner") == 1560


def test_calories_invalid_program():
    with pytest.raises(ValueError):
        calculate_calories(70, "Yoga")


def test_calories_returns_int():
    result = calculate_calories(70, "Muscle Gain")
    assert isinstance(result, int)


# ---------------------------------------------------------------------------
# validate_client_data
# ---------------------------------------------------------------------------

def test_validate_valid_client():
    result = validate_client_data("Alice", 25, 165.0, 65.0)
    assert result["valid"] is True
    assert result["errors"] == []


def test_validate_empty_name():
    result = validate_client_data("", 25, 165.0, 65.0)
    assert result["valid"] is False
    assert len(result["errors"]) >= 1


def test_validate_age_too_young():
    result = validate_client_data("Bob", 5, 165.0, 65.0)
    assert result["valid"] is False


def test_validate_height_out_of_range():
    result = validate_client_data("Bob", 25, 10.0, 65.0)
    assert result["valid"] is False


def test_validate_multiple_errors():
    result = validate_client_data("", 5, 165.0, 65.0)
    assert result["valid"] is False
    assert len(result["errors"]) == 2


# ---------------------------------------------------------------------------
# generate_program
# ---------------------------------------------------------------------------

def test_generate_fat_loss_3day():
    result = generate_program("Fat Loss 3day")
    assert isinstance(result, list)
    assert len(result) > 0
    assert "exercise" in result[0]
    assert "sets" in result[0]
    assert "reps" in result[0]


def test_generate_muscle_gain():
    result = generate_program("Muscle Gain")
    assert all("sets" in ex and "reps" in ex for ex in result)
    assert result[0]["sets"] == 4


def test_generate_deterministic():
    first = generate_program("Beginner")
    second = generate_program("Beginner")
    assert first == second


def test_generate_invalid_program():
    with pytest.raises(ValueError):
        generate_program("Yoga")
