"""
Shared pytest fixtures for all test modules.
"""

import pytest
from app import create_app
from models.store import clients


@pytest.fixture
def client():
    """Provide a Flask test client with a clean in-memory store per test."""
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        clients.clear()
        yield c
        clients.clear()
