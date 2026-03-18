"""Routes for client membership status."""

from flask import Blueprint, jsonify
from utils.helpers import find_client

membership_bp = Blueprint("membership", __name__)


@membership_bp.route("/clients/<string:name>/membership", methods=["GET"])
def get_membership(name: str):
    """Return membership status and renewal date for a client."""
    client = find_client(name)
    return jsonify({
        "client": name,
        "membership_status": client["membership_status"],
        "membership_end": client["membership_end"],
    })
