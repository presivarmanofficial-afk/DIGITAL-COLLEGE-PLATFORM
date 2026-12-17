"""Public landing and healthcheck blueprint."""

from flask import Blueprint, current_app, jsonify, render_template
from sqlalchemy import text

from app.extensions import db

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def landing():
    """Public Digital College Platform landing page (no private data exposed)."""
    return render_template(
        "public/landing.html",
        college_name=current_app.config["DEFAULT_COLLEGE_NAME"],
    )


@public_bp.route("/health")
def health():
    """Lightweight health endpoint verifying database connectivity."""
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception:
        return jsonify({"status": "degraded", "database": "unavailable"}), 503
