PROGRAM_FACTORS = {
    "Fat Loss 3day": 22,
    "Fat Loss 5day": 24,
    "Muscle Gain": 35,
    "Beginner": 26,
}

EXERCISE_LIBRARY = {
    "Fat Loss 3day": [
        "Full Body HIIT", "Circuit Training", "Burpees", "Jump Rope", "Mountain Climbers"
    ],
    "Fat Loss 5day": [
        "HIIT Intervals", "Cardio Circuits", "Cycling", "Rowing", "Battle Ropes"
    ],
    "Muscle Gain": [
        "Squat", "Deadlift", "Bench Press", "Overhead Press", "Pull-Up", "Barbell Row"
    ],
    "Beginner": [
        "Push-Up", "Bodyweight Squat", "Plank", "Dumbbell Row", "Lunge"
    ],
}

_PROGRAM_PARAMS = {
    "Fat Loss 3day":  {"sets": 3, "reps": "12-15"},
    "Fat Loss 5day":  {"sets": 3, "reps": "12-15"},
    "Muscle Gain":    {"sets": 4, "reps": "6-10"},
    "Beginner":       {"sets": 2, "reps": "10-12"},
}


def calculate_bmi(height_cm: float, weight_kg: float) -> dict:
    if height_cm <= 0:
        raise ValueError("height_cm must be greater than 0")
    if weight_kg <= 0:
        raise ValueError("weight_kg must be greater than 0")

    bmi = round(weight_kg / ((height_cm / 100.0) ** 2), 2)

    if bmi < 18.5:
        category, risk = "Underweight", "Low"
    elif bmi < 25.0:
        category, risk = "Normal", "Low"
    elif bmi < 30.0:
        category, risk = "Overweight", "Moderate"
    else:
        category, risk = "Obese", "High"

    return {"bmi": bmi, "category": category, "risk": risk}


def calculate_calories(weight_kg: float, program: str) -> int:
    if program not in PROGRAM_FACTORS:
        raise ValueError(f"Unknown program: '{program}'. Valid options: {list(PROGRAM_FACTORS)}")
    return int(weight_kg * PROGRAM_FACTORS[program])


def validate_client_data(name: str, age, height, weight) -> dict:
    errors = []

    if not name or not str(name).strip():
        errors.append("Name is required")
    elif len(str(name).strip()) < 2:
        errors.append("Name must be at least 2 characters")
    elif len(str(name).strip()) > 100:
        errors.append("Name must be 100 characters or fewer")

    try:
        age_int = int(age)
        if age_int < 10 or age_int > 100:
            errors.append("Age must be between 10 and 100")
    except (TypeError, ValueError):
        errors.append("Age must be a valid number")

    try:
        h = float(height)
        if h < 50.0 or h > 300.0:
            errors.append("Height must be between 50 and 300 cm")
    except (TypeError, ValueError):
        errors.append("Height must be a valid number")

    try:
        w = float(weight)
        if w < 10.0 or w > 500.0:
            errors.append("Weight must be between 10 and 500 kg")
    except (TypeError, ValueError):
        errors.append("Weight must be a valid number")

    return {"valid": len(errors) == 0, "errors": errors}


def generate_program(program_name: str) -> list:
    if program_name not in EXERCISE_LIBRARY:
        raise ValueError(f"Unknown program: '{program_name}'. Valid options: {list(EXERCISE_LIBRARY)}")

    params = _PROGRAM_PARAMS[program_name]
    return [
        {"exercise": ex, "sets": params["sets"], "reps": params["reps"]}
        for ex in EXERCISE_LIBRARY[program_name]
    ]
