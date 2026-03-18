"""Routes for logging and retrieving client workout sessions."""

from flask import Blueprint, jsonify, request, abort
from utils.helpers import find_client

workouts_bp = Blueprint("workouts", __name__)


@workouts_bp.route("/clients/<string:name>/workouts", methods=["GET"])
def get_workouts(name: str):
    """Return all recorded workouts for a client."""
    client = find_client(name)
    return jsonify({"client": name, "workouts": client["workouts"]})


@workouts_bp.route("/clients/<string:name>/workouts", methods=["POST"])
def add_workout(name: str):
    """Log a new workout session for a client."""
    client = find_client(name)
    data = request.get_json(silent=True) or {}

    workout_type = (data.get("type") or "").strip()
    if not workout_type:
        abort(400, description="'type' is required")

    workout = {
        "date": data.get("date", ""),
        "type": workout_type,
        "duration_min": int(data.get("duration_min", 0)),
        "notes": data.get("notes", ""),
    }
    client["workouts"].append(workout)
    return jsonify({"message": "Workout logged", "workout": workout}), 201
