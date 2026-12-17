"""Central model export for SQLAlchemy and Flask-Migrate discovery."""

from app.models.college import AcademicYear, College, Department, PlatformSetting, Section
from app.models.governance import AuditLog
from app.models.user import (
    StudentProfile,
    StudentRoster,
    TeacherInvitationKey,
    TeacherProfile,
    User,
    UserRole,
    UserStatus,
)

__all__ = [
    "College",
    "Department",
    "AcademicYear",
    "Section",
    "PlatformSetting",
    "User",
    "UserRole",
    "UserStatus",
    "TeacherProfile",
    "TeacherInvitationKey",
    "StudentRoster",
    "StudentProfile",
    "AuditLog",
]
