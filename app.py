"""
ACEest Fitness & Gym — Flask Web Application
Converts the desktop fitness management system into a REST API.
"""

from flask import Flask, jsonify, request, abort

app = Flask(__name__)

# ---------------------------------------------------------------------------
# In-memory data store
# ---------------------------------------------------------------------------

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

# clients[name] = {name, age, weight, program, membership_status, workouts:[]}
clients = {}


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def calculate_calories(weight_kg: float, program_name: str) -> int:
    """Return estimated daily calories based on body weight and program."""
    program = PROGRAMS.get(program_name)
    if not program or weight_kg <= 0:
        return 0
    return int(weight_kg * program["calorie_factor"])


def find_client(name: str):
    """Return client dict or abort with 404."""
    client = clients.get(name)
    if not client:
        abort(404, description=f"Client '{name}' not found")
    return client


# ---------------------------------------------------------------------------
# Routes — Health
# ---------------------------------------------------------------------------

@app.route("/health", methods=["GET"])
def health():
    """Liveness probe endpoint."""
    return jsonify({"status": "ok", "service": "ACEest Fitness API"})


# ---------------------------------------------------------------------------
# Routes — Programs
# ---------------------------------------------------------------------------

@app.route("/programs", methods=["GET"])
def list_programs():
    """Return all available fitness programs."""
    return jsonify({
        "programs": [
            {"name": name, "code": data["code"]}
            for name, data in PROGRAMS.items()
        ]
    })


@app.route("/programs/<string:name>", methods=["GET"])
def get_program(name: str):
    """Return full details for a specific program."""
    # Allow lookup by name or code
    program = PROGRAMS.get(name)
    if not program:
        # try by code
        program = next(
            (p for p in PROGRAMS.values() if p["code"].lower() == name.lower()),
            None,
        )
    if not program:
        abort(404, description=f"Program '{name}' not found")
    return jsonify({"name": name, **program})


# ---------------------------------------------------------------------------
# Routes — Clients
# ---------------------------------------------------------------------------

@app.route("/clients", methods=["GET"])
def list_clients():
    """Return all registered clients."""
    return jsonify({"clients": list(clients.keys())})


@app.route("/clients", methods=["POST"])
def create_client():
    """Register a new client."""
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        abort(400, description="'name' is required")
    if name in clients:
        abort(409, description=f"Client '{name}' already exists")

    program = data.get("program", "Beginner")
    if program not in PROGRAMS:
        abort(400, description=f"Invalid program. Choose from: {list(PROGRAMS.keys())}")

    weight = float(data.get("weight", 0))
    clients[name] = {
        "name": name,
        "age": int(data.get("age", 0)),
        "weight": weight,
        "program": program,
        "membership_status": data.get("membership_status", "Active"),
        "membership_end": data.get("membership_end", ""),
        "workouts": [],
    }
    return jsonify({"message": f"Client '{name}' created", "client": clients[name]}), 201


@app.route("/clients/<string:name>", methods=["GET"])
def get_client(name: str):
    """Return a client's full profile."""
    return jsonify(find_client(name))


@app.route("/clients/<string:name>", methods=["PUT"])
def update_client(name: str):
    """Update an existing client's profile fields."""
    client = find_client(name)
    data = request.get_json(silent=True) or {}

    if "program" in data and data["program"] not in PROGRAMS:
        abort(400, description=f"Invalid program. Choose from: {list(PROGRAMS.keys())}")

    updatable = ["age", "weight", "program", "membership_status", "membership_end"]
    for field in updatable:
        if field in data:
            client[field] = data[field]

    return jsonify({"message": f"Client '{name}' updated", "client": client})


@app.route("/clients/<string:name>", methods=["DELETE"])
def delete_client(name: str):
    """Remove a client from the system."""
    find_client(name)
    del clients[name]
    return jsonify({"message": f"Client '{name}' removed"})


# ---------------------------------------------------------------------------
# Routes — Calories
# ---------------------------------------------------------------------------

@app.route("/clients/<string:name>/calories", methods=["GET"])
def get_calories(name: str):
    """Calculate recommended daily calories for the client."""
    client = find_client(name)
    kcal = calculate_calories(client["weight"], client["program"])
    return jsonify({
        "client": name,
        "weight_kg": client["weight"],
        "program": client["program"],
        "estimated_kcal": kcal,
    })


# ---------------------------------------------------------------------------
# Routes — Workouts
# ---------------------------------------------------------------------------

@app.route("/clients/<string:name>/workouts", methods=["GET"])
def get_workouts(name: str):
    """Return all recorded workouts for a client."""
    client = find_client(name)
    return jsonify({"client": name, "workouts": client["workouts"]})


@app.route("/clients/<string:name>/workouts", methods=["POST"])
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


# ---------------------------------------------------------------------------
# Routes — Membership
# ---------------------------------------------------------------------------

@app.route("/clients/<string:name>/membership", methods=["GET"])
def get_membership(name: str):
    """Return membership status for a client."""
    client = find_client(name)
    return jsonify({
        "client": name,
        "membership_status": client["membership_status"],
        "membership_end": client["membership_end"],
    })


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": str(e.description)}), 400


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": str(e.description)}), 404


@app.errorhandler(409)
def conflict(e):
    return jsonify({"error": str(e.description)}), 409


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
