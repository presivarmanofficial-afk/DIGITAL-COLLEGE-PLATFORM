"""Authentication service functions for Phase 1 skeleton and RBAC verification."""

from flask_login import login_user, logout_user

from app.extensions import db
from app.models.mixins import utc_now
from app.models.user import StudentProfile, TeacherProfile, User, UserRole, UserStatus
from app.services.audit_service import record_audit_event


def authenticate_admin(email: str, password: str) -> tuple[User | None, str | None]:
    """Verify administrator email and password against active admin accounts."""
    normalized = (email or "").strip().lower()
    if not normalized or not password:
        return None, "Please enter both your administrator email and password."

    user = User.query.filter_by(
        email=normalized, role=UserRole.ADMIN, is_deleted=False
    ).first()
    if not user or not user.check_password(password):
        return None, "Invalid administrator credentials."
    if user.status != UserStatus.ACTIVE:
        return None, "This administrator account is currently inactive."
    return user, None


def authenticate_teacher(identifier: str, password: str) -> tuple[User | None, str | None]:
    """Verify teacher login by email or employee ID."""
    cleaned = (identifier or "").strip()
    if not cleaned or not password:
        return None, "Please enter your email or employee ID and password."

    user = User.query.filter_by(
        email=cleaned.lower(), role=UserRole.TEACHER, is_deleted=False
    ).first()

    if not user:
        profile = TeacherProfile.query.filter_by(employee_id=cleaned).first()
        if profile and profile.user and not profile.user.is_deleted:
            user = profile.user

    if not user or not user.check_password(password):
        return None, "Invalid teacher credentials."
    if user.status == UserStatus.SUSPENDED:
        return None, "Your account is currently suspended. Contact your administrator."
    if user.status != UserStatus.ACTIVE:
        return None, "Your teacher account is not active."
    return user, None


def authenticate_student(reg_number: str, password: str) -> tuple[User | None, str | None]:
    """Verify student login by college registration number."""
    cleaned = (reg_number or "").strip().upper()
    if not cleaned or not password:
        return None, "Please enter your registration number and password."

    profile = StudentProfile.query.filter_by(registration_number=cleaned).first()
    user = profile.user if profile else None
    if not user or user.is_deleted or user.role != UserRole.STUDENT or not user.check_password(password):
        return None, "Invalid registration number or password."
    if user.status == UserStatus.SUSPENDED:
        return None, "Your student account is currently suspended. Review details with your department."
    if user.status != UserStatus.ACTIVE:
        return None, "Your student account is not active."
    return user, None


def complete_login(user: User, remember: bool = False) -> None:
    """Sign in the user, update last login timestamp, and record an audit event."""
    user.last_login_at = utc_now()
    record_audit_event(
        college_id=user.college_id,
        actor_user_id=user.id,
        action="auth.login",
        target_type="user",
        target_id=user.id,
        metadata={"role": user.role},
    )
    db.session.commit()
    login_user(user, remember=remember)


def complete_logout(user: User) -> None:
    """Audit and terminate the active user session."""
    if user and user.is_authenticated:
        record_audit_event(
            college_id=user.college_id,
            actor_user_id=user.id,
            action="auth.logout",
            target_type="user",
            target_id=user.id,
            metadata={"role": user.role},
        )
        db.session.commit()
    logout_user()
