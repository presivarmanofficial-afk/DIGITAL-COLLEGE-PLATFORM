"""Reusable SQLAlchemy model mixins for timestamps and multi-college tenancy."""

from datetime import datetime, timezone

from app.extensions import db


def utc_now() -> datetime:
    """Return timezone-aware current UTC timestamp."""
    return datetime.now(timezone.utc)


class TimestampMixin:
    """Standard created/updated UTC timestamps."""

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )


class TenantMixin:
    """Scopes institutional records to a specific College for future multi-tenancy."""

    college_id = db.Column(
        db.Integer,
        db.ForeignKey("colleges.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
