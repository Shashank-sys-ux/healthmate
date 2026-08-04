"""
app.py
------
The application entry point.

This file uses the "application factory" pattern: create_app() builds and
returns a configured Flask app. This makes the app easy to test and keeps
setup code in one place.

Run locally with:
    python app.py
"""

import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from models import db
from routes.auth_routes import auth_bp
from routes.report_routes import reports_bp


def create_app(config_class=Config):
    """Build, configure, and return the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Make sure the folders we need actually exist.
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)

    # --- Initialise extensions ---
    db.init_app(app)              # SQLAlchemy (database)
    JWTManager(app)               # JWT authentication
    CORS(app)                     # allow the frontend to call the API

    # --- Register route groups (blueprints) ---
    app.register_blueprint(auth_bp)
    app.register_blueprint(reports_bp)

    # --- Health check (no authentication required) ---
    @app.route("/api/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "healthy", "service": "HealthMate API"}), 200

    # --- Consistent JSON error handlers ---
    # These make sure the frontend always receives clean JSON, never a raw
    # HTML error page or a Python stack trace.
    _register_error_handlers(app)

    # --- Create database tables if they do not exist yet ---
    with app.app_context():
        db.create_all()

    return app


def _register_error_handlers(app):
    """Attach JSON error handlers for common HTTP errors."""

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad request."}), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({"error": "Unauthorized."}), 401

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method not allowed."}), 405

    @app.errorhandler(413)
    def payload_too_large(error):
        return jsonify({"error": "Uploaded file is too large."}), 413

    @app.errorhandler(500)
    def server_error(error):
        # We deliberately do NOT expose the internal error details.
        return jsonify({"error": "Internal server error."}), 500


# Create a module-level app so tools like `flask run` can find it,
# and so `python app.py` works directly.
app = create_app()


if __name__ == "__main__":
    # debug=True is fine for local development / a student demo.
    app.run(host="127.0.0.1", port=5000, debug=True)
