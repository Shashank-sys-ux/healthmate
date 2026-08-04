"""
config.py
---------
Central place for application configuration.

All secrets and environment-specific values are loaded from environment
variables (see .env.example). This keeps secrets out of the source code and
makes it easy to change settings without editing Python files.
"""

import os
from datetime import timedelta

from dotenv import load_dotenv

# Load variables from a local .env file (if it exists) into os.environ.
# In production you would set real environment variables instead.
load_dotenv()

# The folder that this config.py file lives in (the "backend" folder).
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration shared by the whole application."""

    # Secret key used by Flask for signing things like sessions.
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret")

    # Secret key used specifically for signing JWT tokens.
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "change-this-jwt-secret")

    # How long a login token stays valid before the user must log in again.
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)

    # Database connection string.
    # Default is a local SQLite file stored inside the "instance" folder.
    # Because we use SQLAlchemy, this can later be swapped for a PostgreSQL
    # URL (e.g. postgresql://user:pass@host/dbname) without changing our code.
    DATABASE_URL = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(BASE_DIR, "instance", "healthmate.db"),
    )

    # If a relative SQLite path is given (e.g. from .env), turn it into an
    # absolute path based on this backend folder. This makes the app work no
    # matter which directory you start it from.
    if DATABASE_URL.startswith("sqlite:///") and not os.path.isabs(
        DATABASE_URL.replace("sqlite:///", "", 1)
    ):
        relative_path = DATABASE_URL.replace("sqlite:///", "", 1)
        DATABASE_URL = "sqlite:///" + os.path.join(BASE_DIR, relative_path)

    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Where uploaded files are saved on disk.
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

    # File upload rules.
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB maximum upload size.

    # Minimum password length enforced during registration.
    MIN_PASSWORD_LENGTH = 6
