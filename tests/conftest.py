import pytest
from app import app as flask_app, init_db


@pytest.fixture
def client(tmp_path):
    db_file = str(tmp_path / "test.db")
    flask_app.config.update(
        TESTING=True,
        DB_PATH=db_file,
        SECRET_KEY="test-secret",
        WTF_CSRF_ENABLED=False,
    )
    with flask_app.test_client() as c:
        with flask_app.app_context():
            init_db()
        yield c


@pytest.fixture
def logged_in_client(client):
    """Test client with an active admin session."""
    client.post("/login", data={"username": "admin", "password": "admin"},
                follow_redirects=False)
    return client
