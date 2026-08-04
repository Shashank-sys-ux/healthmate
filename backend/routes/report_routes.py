"""
routes/report_routes.py
------------------------
API endpoints for uploading and managing medical document reports.

All endpoints here are PROTECTED: the caller must send a valid JWT token.

Endpoints:
    POST   /api/reports/upload   - upload a document, run OCR, save a report
    GET    /api/reports          - list the current user's reports
    GET    /api/reports/<id>     - view one report (must be owned by the user)
    DELETE /api/reports/<id>     - delete one report (must be owned by the user)
"""

import os
import uuid

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from werkzeug.utils import secure_filename

from models import Report, db
from services.ocr_service import OCRException, extract_text
from services.report_service import generate_summary

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


def _is_allowed_file(filename):
    """Return True if the file has an allowed image extension."""
    if "." not in filename:
        return False
    extension = filename.rsplit(".", 1)[1].lower()
    return extension in current_app.config["ALLOWED_EXTENSIONS"]


@reports_bp.route("/upload", methods=["POST"])
@jwt_required()
def upload_report():
    """Upload an image, extract its text, summarise it, and save the report."""
    user_id = int(get_jwt_identity())

    # 1. Make sure a file was actually sent.
    if "file" not in request.files:
        return jsonify({"error": "No file was included in the request."}), 400

    uploaded_file = request.files["file"]
    if uploaded_file.filename == "":
        return jsonify({"error": "No file was selected."}), 400

    # 2. Validate the file type.
    if not _is_allowed_file(uploaded_file.filename):
        allowed = ", ".join(sorted(current_app.config["ALLOWED_EXTENSIONS"]))
        return (
            jsonify({"error": f"Unsupported file type. Allowed types: {allowed}."}),
            400,
        )

    # 3. Build a safe, unique filename. We never trust the original name.
    #    secure_filename strips dangerous characters; the uuid prefix avoids
    #    two uploads overwriting each other.
    safe_name = secure_filename(uploaded_file.filename)
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)

    # 4. Save the file to disk.
    uploaded_file.save(save_path)

    # 5. Run OCR. If it fails, remove the saved file and return a clean error.
    try:
        extracted_text = extract_text(save_path)
    except OCRException as error:
        if os.path.exists(save_path):
            os.remove(save_path)
        return jsonify({"error": str(error)}), 400

    # 6. Build a simple structured summary from the text.
    summary = generate_summary(extracted_text)

    # 7. Save the report in the database, linked to the current user.
    report = Report(
        user_id=user_id,
        filename=safe_name,  # store the readable name for display.
        extracted_text=extracted_text,
        summary=summary,
    )
    db.session.add(report)
    db.session.commit()

    return (
        jsonify(
            {
                "message": "Report processed successfully",
                "report": report.to_full_dict(),
            }
        ),
        201,
    )


@reports_bp.route("", methods=["GET"])
@jwt_required()
def list_reports():
    """Return all reports belonging to the current user, newest first."""
    user_id = int(get_jwt_identity())

    reports = (
        Report.query.filter_by(user_id=user_id)
        .order_by(Report.uploaded_at.desc())
        .all()
    )

    return jsonify({"reports": [r.to_summary_dict() for r in reports]}), 200


@reports_bp.route("/<int:report_id>", methods=["GET"])
@jwt_required()
def get_report(report_id):
    """Return a single report, but only if it belongs to the current user."""
    user_id = int(get_jwt_identity())

    report = Report.query.filter_by(id=report_id, user_id=user_id).first()

    # If the report does not exist OR belongs to someone else, return 404.
    # (Using 404 instead of 403 avoids revealing that the report exists.)
    if not report:
        return jsonify({"error": "Report not found."}), 404

    return jsonify({"report": report.to_full_dict()}), 200


@reports_bp.route("/<int:report_id>", methods=["DELETE"])
@jwt_required()
def delete_report(report_id):
    """Delete a report (and its file) if it belongs to the current user."""
    user_id = int(get_jwt_identity())

    report = Report.query.filter_by(id=report_id, user_id=user_id).first()
    if not report:
        return jsonify({"error": "Report not found."}), 404

    # Try to remove the stored file from disk if it still exists.
    # We saved files with a unique prefix, so we search for a matching file.
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    for name in os.listdir(upload_folder):
        if name.endswith(report.filename):
            file_path = os.path.join(upload_folder, name)
            if os.path.exists(file_path):
                os.remove(file_path)
            break

    db.session.delete(report)
    db.session.commit()

    return jsonify({"message": "Report deleted successfully."}), 200
