"""
routes/auth_routes.py
---------------------
API endpoints for user registration and login.

Endpoints:
    POST /api/auth/register  - create a new account
    POST /api/auth/login     - log in and receive a JWT token

We use Flask Blueprints to keep related routes grouped together.
"""

import re

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import create_access_token

from models import User, db

# A Blueprint is a group of routes. It is registered on the app in app.py.
auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# A simple regex to check that an email looks valid (not a full RFC validator,
# just enough to catch obvious mistakes).
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/register", methods=["POST"])
def register():
    """Create a new user account."""
    # request.get_json() reads the JSON body. silent=True avoids a crash if the
    # body is missing or not valid JSON; we handle that ourselves below.
    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    # --- Validation ---
    if not name:
        return jsonify({"error": "Name is required."}), 400
    if not email or not EMAIL_PATTERN.match(email):
        return jsonify({"error": "A valid email is required."}), 400

    min_len = current_app.config["MIN_PASSWORD_LENGTH"]
    if len(password) < min_len:
        return (
            jsonify({"error": f"Password must be at least {min_len} characters."}),
            400,
        )

    # Reject duplicate emails (409 Conflict is the correct status code here).
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    # --- Create the user ---
    user = User(name=name, email=email)
    user.set_password(password)  # hashes the password before storing.

    db.session.add(user)
    db.session.commit()

    return (
        jsonify({"message": "Account created successfully.", "user": user.to_dict()}),
        201,
    )


@auth_bp.route("/login", methods=["POST"])
def login():
    """Log in an existing user and return a JWT access token."""
    data = request.get_json(silent=True) or {}

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()

    # Use the same generic message whether the email or password is wrong.
    # This avoids revealing which emails are registered.
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401

    # The token "identity" is the user's id (as a string). Later, protected
    # endpoints read this id to know who is making the request.
    access_token = create_access_token(identity=str(user.id))

    return (
        jsonify(
            {
                "message": "Login successful.",
                "access_token": access_token,
                "user": user.to_dict(),
            }
        ),
        200,
    )
