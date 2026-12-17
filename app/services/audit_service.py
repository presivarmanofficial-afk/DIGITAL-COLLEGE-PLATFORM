"""Centralized audit logging helper."""

from flask import request

from app.extensions import db
from app.models.governance import AuditLog


def record_audit_event(
    *,
    college_id: int,
    action: str,
    actor_user_id: int | None = None,
    target_type: str | None = None,
    target_id: str | int | None = None,
    metadata: dict | None = None,
) -> AuditLog:
    """Append an audit log entry inside the current database transaction."""
    ip_addr = None
    try:
        ip_addr = request.headers.get("X-Forwarded-For", request.remote_addr)
        if ip_addr and "," in ip_addr:
            ip_addr = ip_addr.split(",")[0].strip()
    except RuntimeError:
        ip_addr = "cli"

    entry = AuditLog(
        college_id=college_id,
        actor_user_id=actor_user_id,
        action=action,
        target_type=target_type,
        target_id=str(target_id) if target_id is not None else None,
        metadata_json=metadata or {},
        ip_address=ip_addr,
    )
    db.session.add(entry)
    return entry
