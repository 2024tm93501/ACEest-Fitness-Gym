"""
Shared helper functions used across multiple route modules.
"""

from flask import abort
from models.store import clients


def find_client(name: str) -> dict:
    """Return the client dict by name, or abort with 404 if not found."""
    client = clients.get(name)
    if not client:
        abort(404, description=f"Client '{name}' not found")
    return client
