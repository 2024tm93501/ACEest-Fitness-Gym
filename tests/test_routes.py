import json
import pytest


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

def test_login_page_loads(client):
    resp = client.get("/login")
    assert resp.status_code == 200
    assert b"Login" in resp.data


def test_login_valid_credentials(client):
    resp = client.post("/login", data={"username": "admin", "password": "admin"})
    assert resp.status_code == 302
    assert "/dashboard" in resp.headers["Location"]


def test_login_invalid_credentials(client):
    resp = client.post("/login", data={"username": "admin", "password": "wrong"})
    assert resp.status_code == 200
    assert b"Invalid" in resp.data


def test_dashboard_requires_login(client):
    resp = client.get("/dashboard")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_logout_clears_session(logged_in_client):
    logged_in_client.get("/logout")
    resp = logged_in_client.get("/dashboard")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


# ---------------------------------------------------------------------------
# API: /api/bmi
# ---------------------------------------------------------------------------

def test_api_bmi_valid(client):
    resp = client.post(
        "/api/bmi",
        data=json.dumps({"height_cm": 170, "weight_kg": 70}),
        content_type="application/json",
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert "bmi" in body
    assert "category" in body


def test_api_bmi_missing_field(client):
    resp = client.post(
        "/api/bmi",
        data=json.dumps({}),
        content_type="application/json",
    )
    assert resp.status_code == 400


def test_api_bmi_zero_height(client):
    resp = client.post(
        "/api/bmi",
        data=json.dumps({"height_cm": 0, "weight_kg": 70}),
        content_type="application/json",
    )
    assert resp.status_code == 400


# ---------------------------------------------------------------------------
# API: /api/calories
# ---------------------------------------------------------------------------

def test_api_calories_valid(client):
    resp = client.post(
        "/api/calories",
        data=json.dumps({"weight_kg": 70, "program": "Muscle Gain"}),
        content_type="application/json",
    )
    assert resp.status_code == 200
    body = resp.get_json()
    assert "calories" in body
    assert body["calories"] == 2450  # 70 kg * 35 factor = 2450


def test_api_calories_bad_program(client):
    resp = client.post(
        "/api/calories",
        data=json.dumps({"weight_kg": 70, "program": "Yoga"}),
        content_type="application/json",
    )
    assert resp.status_code == 400


# ---------------------------------------------------------------------------
# Client routes
# ---------------------------------------------------------------------------

def test_add_client_requires_login(client):
    resp = client.get("/client/add")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_add_client_post_valid(logged_in_client):
    resp = logged_in_client.post("/client/add", data={
        "name": "Test User",
        "age": "28",
        "height": "170",
        "weight": "70",
        "program": "Beginner",
        "membership_status": "Active",
        "membership_end": "2026-12-31",
    })
    assert resp.status_code == 302
    assert "/dashboard" in resp.headers["Location"]


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "healthy"
