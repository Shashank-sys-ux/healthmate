"""
tests/test_app.py
-----------------
A small set of backend tests using pytest.

These tests use an in-memory SQLite database so they never touch your real
data. They cover the most important behaviours:
  - health check
  - registration (success + validation + duplicate)
  - login (success + invalid credentials)
  - protected endpoints require a valid JWT

Run from the "backend" folder with:
    pytest
"""

import os
import sys

import pytest

# Make sure we can import the app modules when running pytest from anywhere.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app  # noqa: E402
from config import Config    # noqa: E402
from models import db        # noqa: E402


class TestConfig(Config):
    """Test settings: use an in-memory database and simple secrets."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "test-secret"
    JWT_SECRET_KEY = "test-jwt-secret"


@pytest.fixture
def client():
    """Create a fresh app and test client for each test."""
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
    with app.test_client() as test_client:
        yield test_client


def register_user(client, name="Test User", email="test@example.com",
                  password="password123"):
    """Helper to register a user."""
    return client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": password},
    )


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_register_success(client):
    response = register_user(client)
    assert response.status_code == 201
    data = response.get_json()
    assert data["user"]["email"] == "test@example.com"


def test_register_missing_name(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "a@b.com", "password": "password123"},
    )
    assert response.status_code == 400


def test_register_short_password(client):
    response = client.post(
        "/api/auth/register",
        json={"name": "A", "email": "a@b.com", "password": "123"},
    )
    assert response.status_code == 400


def test_register_duplicate_email(client):
    register_user(client)
    response = register_user(client)  # same email again.
    assert response.status_code == 409


def test_login_success(client):
    register_user(client)
    response = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    assert "access_token" in response.get_json()


def test_login_invalid_password(client):
    register_user(client)
    response = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_protected_endpoint_without_token(client):
    response = client.get("/api/reports")
    # Missing JWT should not be allowed.
    assert response.status_code == 401


def test_protected_endpoint_with_token(client):
    register_user(client)
    login = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "password123"},
    )
    token = login.get_json()["access_token"]

    response = client.get(
        "/api/reports",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.get_json()["reports"] == []
