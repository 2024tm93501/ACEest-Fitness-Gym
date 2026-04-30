"""Routes for browsing fitness programs."""

from flask import Blueprint, jsonify, abort
from models.store import PROGRAMS

programs_bp = Blueprint("programs", __name__)


@programs_bp.route("/programs", methods=["GET"])
def list_programs():
    """Return all available fitness programs."""
    return jsonify({
        "programs": [
            {"name": name, "code": data["code"]}
            for name, data in PROGRAMS.items()
        ]
    })


@programs_bp.route("/programs/<string:name>", methods=["GET"])
def get_program(name: str):
    """Return full details for a specific program by name or code."""
    program = PROGRAMS.get(name)
    if not program:
        program = next(
            (p for p in PROGRAMS.values() if p["code"].lower() == name.lower()),
            None,
        )
    if not program:
        abort(404, description=f"Program '{name}' not found")
    return jsonify({"name": name, **program})
