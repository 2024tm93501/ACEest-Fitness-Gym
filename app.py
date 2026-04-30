import os
import sqlite3
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, jsonify, flash, g
)
from business_logic import (
    calculate_bmi, calculate_calories, validate_client_data, generate_program,
    PROGRAM_FACTORS
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "aceest-dev-secret-2024")

DB_PATH = os.environ.get("DB_PATH", "aceest.db")

APP_VERSION = "3.2.4"

# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------


def get_db():
    db_path = app.config.get("DB_PATH", DB_PATH)
    if "db" not in g:
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            role     TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS clients (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            name             TEXT UNIQUE NOT NULL,
            age              INTEGER,
            height           REAL,
            weight           REAL,
            program          TEXT,
            calories         INTEGER,
            target_weight    REAL,
            target_adherence INTEGER,
            membership_status TEXT DEFAULT 'Active',
            membership_end   TEXT
        );
        CREATE TABLE IF NOT EXISTS progress (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT,
            week        TEXT,
            adherence   INTEGER
        );
        CREATE TABLE IF NOT EXISTS workouts (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name  TEXT,
            date         TEXT,
            workout_type TEXT,
            duration_min INTEGER,
            notes        TEXT
        );
        CREATE TABLE IF NOT EXISTS exercises (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            workout_id INTEGER,
            name       TEXT,
            sets       INTEGER,
            reps       INTEGER,
            weight     REAL
        );
        CREATE TABLE IF NOT EXISTS metrics (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT,
            date        TEXT,
            weight      REAL,
            waist       REAL,
            bodyfat     REAL
        );
    """)
    db.execute(
        "INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)",
        ("admin", "admin", "Admin")
    )
    db.commit()


# ---------------------------------------------------------------------------
# Auth guard
# ---------------------------------------------------------------------------

OPEN_ROUTES = {"login", "health", "static"}


@app.before_request
def require_login():
    if request.endpoint in OPEN_ROUTES:
        return
    # API endpoints are stateless calculation helpers — no session required
    if request.path.startswith("/api/"):
        return
    if "username" not in session:
        return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = get_db()
        row = db.execute(
            "SELECT role FROM users WHERE username = ? AND password = ?",
            (username, password)
        ).fetchone()
        if row:
            session["username"] = username
            session["role"] = row["role"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password. Try admin / admin.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    db = get_db()
    clients = db.execute(
        "SELECT id, name, age, program, calories, membership_status, membership_end FROM clients ORDER BY name"
    ).fetchall()
    return render_template("dashboard.html", clients=clients, username=session.get("username"))


# ---------------------------------------------------------------------------
# Client CRUD
# ---------------------------------------------------------------------------

@app.route("/client/add", methods=["GET", "POST"])
def add_client():
    programs = list(PROGRAM_FACTORS.keys())
    if request.method == "POST":
        data = _extract_client_form()
        result = validate_client_data(data["name"], data["age"], data["height"], data["weight"])
        if not result["valid"]:
            for err in result["errors"]:
                flash(err, "danger")
            return render_template("client_form.html", action="Add", programs=programs, data=data), 400

        try:
            calories = calculate_calories(float(data["weight"]), data["program"])
        except (ValueError, TypeError):
            calories = None

        db = get_db()
        try:
            db.execute(
                """INSERT INTO clients (name, age, height, weight, program, calories,
                   membership_status, membership_end)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (data["name"].strip(), int(data["age"]), float(data["height"]),
                 float(data["weight"]), data["program"], calories,
                 data["membership_status"], data["membership_end"] or None)
            )
            db.commit()
        except sqlite3.IntegrityError:
            flash("A client with that name already exists.", "danger")
            return render_template("client_form.html", action="Add", programs=programs, data=data), 400

        flash(f"Client '{data['name'].strip()}' added successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("client_form.html", action="Add", programs=programs, data={})


@app.route("/client/<int:client_id>")
def view_client(client_id):
    db = get_db()
    client = db.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
    if client is None:
        flash("Client not found.", "danger")
        return redirect(url_for("dashboard"))

    bmi_info = None
    if client["height"] and client["weight"]:
        try:
            bmi_info = calculate_bmi(client["height"], client["weight"])
        except ValueError:
            pass

    program_exercises = []
    if client["program"]:
        try:
            program_exercises = generate_program(client["program"])
        except ValueError:
            pass

    return render_template(
        "client_detail.html",
        client=client,
        bmi_info=bmi_info,
        program_exercises=program_exercises
    )


@app.route("/client/<int:client_id>/edit", methods=["GET", "POST"])
def edit_client(client_id):
    db = get_db()
    client = db.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
    if client is None:
        flash("Client not found.", "danger")
        return redirect(url_for("dashboard"))

    programs = list(PROGRAM_FACTORS.keys())
    if request.method == "POST":
        data = _extract_client_form()
        result = validate_client_data(data["name"], data["age"], data["height"], data["weight"])
        if not result["valid"]:
            for err in result["errors"]:
                flash(err, "danger")
            return render_template(
                "client_form.html", action="Edit",
                programs=programs, data=data, client_id=client_id
            ), 400

        try:
            calories = calculate_calories(float(data["weight"]), data["program"])
        except (ValueError, TypeError):
            calories = None

        db.execute(
            """UPDATE clients SET name=?, age=?, height=?, weight=?, program=?, calories=?,
               membership_status=?, membership_end=? WHERE id=?""",
            (data["name"].strip(), int(data["age"]), float(data["height"]),
             float(data["weight"]), data["program"], calories,
             data["membership_status"], data["membership_end"] or None, client_id)
        )
        db.commit()
        flash("Client updated successfully.", "success")
        return redirect(url_for("view_client", client_id=client_id))

    return render_template("client_form.html", action="Edit", programs=programs,
                           data=dict(client), client_id=client_id)


@app.route("/client/<int:client_id>/delete", methods=["POST"])
def delete_client(client_id):
    db = get_db()
    db.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    db.commit()
    flash("Client deleted.", "success")
    return redirect(url_for("dashboard"))


def _extract_client_form():
    return {
        "name": request.form.get("name", ""),
        "age": request.form.get("age", ""),
        "height": request.form.get("height", ""),
        "weight": request.form.get("weight", ""),
        "program": request.form.get("program", ""),
        "membership_status": request.form.get("membership_status", "Active"),
        "membership_end": request.form.get("membership_end", ""),
    }


# ---------------------------------------------------------------------------
# JSON API endpoints
# ---------------------------------------------------------------------------

@app.route("/api/bmi", methods=["POST"])
def api_bmi():
    body = request.get_json(silent=True) or {}
    height_cm = body.get("height_cm")
    weight_kg = body.get("weight_kg")
    if height_cm is None or weight_kg is None:
        return jsonify({"error": "height_cm and weight_kg are required"}), 400
    try:
        result = calculate_bmi(float(height_cm), float(weight_kg))
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(result)


@app.route("/api/calories", methods=["POST"])
def api_calories():
    body = request.get_json(silent=True) or {}
    weight_kg = body.get("weight_kg")
    program = body.get("program")
    if weight_kg is None or program is None:
        return jsonify({"error": "weight_kg and program are required"}), 400
    try:
        calories = calculate_calories(float(weight_kg), program)
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"calories": calories})


@app.route("/api/clients")
def api_clients():
    db = get_db()
    rows = db.execute("SELECT * FROM clients ORDER BY name").fetchall()
    return jsonify([dict(r) for r in rows])


# ---------------------------------------------------------------------------
# Health check (Docker / Kubernetes probe)
# ---------------------------------------------------------------------------

@app.route("/health")
def health():
    return jsonify({"status": "healthy", "version": APP_VERSION})


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
