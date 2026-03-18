"""
ACEest Fitness & Gym — Flask Application Factory.
Registers all route blueprints and error handlers.
"""

from flask import Flask, jsonify

from routes.health import health_bp
from routes.programs import programs_bp
from routes.clients import clients_bp
from routes.workouts import workouts_bp
from routes.membership import membership_bp


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)

    # Register blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(programs_bp)
    app.register_blueprint(clients_bp)
    app.register_blueprint(workouts_bp)
    app.register_blueprint(membership_bp)

    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": str(e.description)}), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": str(e.description)}), 404

    @app.errorhandler(409)
    def conflict(e):
        return jsonify({"error": str(e.description)}), 409

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
