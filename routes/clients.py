"""Routes for client profile management (CRUD)."""

from flask import Blueprint, jsonify, request, abort
from models.store import clients, PROGRAMS
from utils.helpers import find_client
from utils.calculations import calculate_calories

clients_bp = Blueprint("clients", __name__)


@clients_bp.route("/clients", methods=["GET"])
def list_clients():
    """Return all registered client names."""
    return jsonify({"clients": list(clients.keys())})


@clients_bp.route("/clients", methods=["POST"])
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


@clients_bp.route("/clients/<string:name>", methods=["GET"])
def get_client(name: str):
    """Return a client's full profile."""
    return jsonify(find_client(name))


@clients_bp.route("/clients/<string:name>", methods=["PUT"])
def update_client(name: str):
    """Update an existing client's profile fields."""
    client = find_client(name)
    data = request.get_json(silent=True) or {}

    if "program" in data and data["program"] not in PROGRAMS:
        abort(400, description=f"Invalid program. Choose from: {list(PROGRAMS.keys())}")

    for field in ["age", "weight", "program", "membership_status", "membership_end"]:
        if field in data:
            client[field] = data[field]

    return jsonify({"message": f"Client '{name}' updated", "client": client})


@clients_bp.route("/clients/<string:name>", methods=["DELETE"])
def delete_client(name: str):
    """Remove a client from the system."""
    find_client(name)
    del clients[name]
    return jsonify({"message": f"Client '{name}' removed"})


@clients_bp.route("/clients/<string:name>/calories", methods=["GET"])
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
