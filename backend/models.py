"""
models.py
---------
Database models (tables) defined using SQLAlchemy ORM.

We define two tables:
  1. User   - a person who registers and logs in.
  2. Report - a processed medical document that belongs to a user.

The relationship is one-to-many: one User can have many Reports.
"""

from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

# The single SQLAlchemy object used across the whole app.
# It is initialised with the Flask app inside app.py (db.init_app(app)).
db = SQLAlchemy()


class User(db.Model):
    """A registered user of HealthMate."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    # Email must be unique so two accounts cannot share the same email.
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    # We NEVER store the plain password, only a secure hash of it.
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # One user can have many reports. If a user is deleted, their reports go too.
    reports = db.relationship(
        "Report",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan",
    )

    def set_password(self, plain_password):
        """Hash the given plain-text password and store the hash."""
        self.password_hash = generate_password_hash(plain_password)

    def check_password(self, plain_password):
        """Return True if the given password matches the stored hash."""
        return check_password_hash(self.password_hash, plain_password)

    def to_dict(self):
        """Return a safe dictionary of user data (never includes the password)."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
        }


class Report(db.Model):
    """A processed medical document belonging to one user."""

    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    # Foreign key linking this report to the user who owns it.
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    extracted_text = db.Column(db.Text, nullable=True)
    summary = db.Column(db.Text, nullable=True)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_summary_dict(self):
        """Short version used in the report list (dashboard history)."""
        return {
            "id": self.id,
            "filename": self.filename,
            "summary": self.summary,
            "uploaded_at": self.uploaded_at.isoformat(),
        }

    def to_full_dict(self):
        """Full version used when viewing a single report."""
        return {
            "id": self.id,
            "filename": self.filename,
            "extracted_text": self.extracted_text,
            "summary": self.summary,
            "uploaded_at": self.uploaded_at.isoformat(),
        }
