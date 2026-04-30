"""
Business logic utilities — calorie estimation and related calculations.
"""

from models.store import PROGRAMS


def calculate_calories(weight_kg: float, program_name: str) -> int:
    """Return estimated daily calories based on body weight and program type."""
    program = PROGRAMS.get(program_name)
    if not program or weight_kg <= 0:
        return 0
    return int(weight_kg * program["calorie_factor"])
