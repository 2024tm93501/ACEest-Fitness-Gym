"""
Shared in-memory data store.
Contains the PROGRAMS catalogue and the clients runtime dictionary.
"""

PROGRAMS = {
    "Fat Loss": {
        "code": "FL",
        "workout": (
            "Mon: Back Squat 5x5 + Core\n"
            "Tue: EMOM 20min Assault Bike\n"
            "Wed: Bench Press + 21-15-9\n"
            "Thu: Deadlift + Box Jumps\n"
            "Fri: Zone 2 Cardio 30min"
        ),
        "diet": (
            "Breakfast: Egg Whites + Oats\n"
            "Lunch: Grilled Chicken + Brown Rice\n"
            "Dinner: Fish Curry + Millet Roti\n"
            "Target: 2000 kcal"
        ),
        "calorie_factor": 22,
    },
    "Muscle Gain": {
        "code": "MG",
        "workout": (
            "Mon: Squat 5x5\n"
            "Tue: Bench 5x5\n"
            "Wed: Deadlift 4x6\n"
            "Thu: Front Squat 4x8\n"
            "Fri: Incline Press 4x10\n"
            "Sat: Barbell Rows 4x10"
        ),
        "diet": (
            "Breakfast: Eggs + Peanut Butter Oats\n"
            "Lunch: Chicken Biryani\n"
            "Dinner: Mutton Curry + Rice\n"
            "Target: 3200 kcal"
        ),
        "calorie_factor": 35,
    },
    "Beginner": {
        "code": "BG",
        "workout": (
            "Full Body Circuit: Air Squats, Ring Rows, Push-ups\n"
            "Focus: Technique and Consistency"
        ),
        "diet": (
            "Balanced Tamil Meals: Idli / Dosa / Rice + Dal\n"
            "Protein Target: 120g per day"
        ),
        "calorie_factor": 26,
    },
}

# Runtime client store: {name: client_dict}
clients = {}
