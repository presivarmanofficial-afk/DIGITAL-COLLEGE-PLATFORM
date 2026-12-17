"""Institutional seeding and initial administrator bootstrap service."""

from app.extensions import db
from app.models.college import College, Department, PlatformSetting
from app.models.user import User, UserRole, UserStatus
from app.services.audit_service import record_audit_event

DEFAULT_DEPARTMENTS = (
    ("CSE", "Computer Science and Engineering"),
    ("ECE", "Electronics and Communication Engineering"),
    ("EEE", "Electrical and Electronics Engineering"),
    ("MECH", "Mechanical Engineering"),
    ("CIVIL", "Civil Engineering"),
    ("IT", "Information Technology"),
    ("AIDS", "Artificial Intelligence and Data Science"),
)

DEFAULT_SETTINGS = (
    (
        "academic_thresholds",
        {
            "attendance_minimum_percent": None,
            "attendance_warning_percent": None,
            "cia_pass_percent": None,
            "sgpa_attention_threshold": None,
            "configured": False,
        },
        "Admin-configurable Student Radar academic alert thresholds.",
    ),
    (
        "cia_policy",
        {
            "cia1_max_marks": None,
            "cia2_max_marks": None,
            "configured": False,
        },
        "Admin-configurable internal examination maximum marks.",
    ),
    (
        "student_activation_policy",
        {
            "activation_code_expiry_hours": 72,
            "configured": True,
        },
        "Validity window (hours) for college-issued student activation codes.",
    ),
)


def ensure_default_college(name: str, code: str, timezone_name: str) -> College:
    """Create or retrieve the primary college tenant and baseline structure."""
    college = College.query.filter_by(code=code).first()
    if not college:
        slug = name.lower().replace(" ", "-")
        college = College(
            name=name,
            code=code,
            slug=slug,
            timezone=timezone_name,
            is_active=True,
        )
        db.session.add(college)
        db.session.flush()

    if Department.query.filter_by(college_id=college.id).count() == 0:
        for dept_code, dept_name in DEFAULT_DEPARTMENTS:
            db.session.add(
                Department(
                    college_id=college.id,
                    code=dept_code,
                    name=dept_name,
                    is_active=True,
                )
            )

    for key, value, desc in DEFAULT_SETTINGS:
        exists = PlatformSetting.query.filter_by(
            college_id=college.id, setting_key=key
        ).first()
        if not exists:
            db.session.add(
                PlatformSetting(
                    college_id=college.id,
                    setting_key=key,
                    setting_value_json=value,
                    description=desc,
                )
            )

    db.session.commit()
    return college


def create_initial_admin(
    *,
    college: College,
    email: str,
    password: str,
    full_name: str,
) -> User:
    """
    Provision the initial College Administrator account securely.

    Refuses to create an unrestricted second admin through bootstrap.
    """
    normalized_email = email.strip().lower()
    if not normalized_email or len(password) < 8:
        raise ValueError("A valid email and a password of at least 8 characters are required.")

    existing_admin = User.query.filter_by(
        college_id=college.id, role=UserRole.ADMIN, is_deleted=False
    ).first()
    if existing_admin:
        raise RuntimeError(
            f"An administrator account already exists for {college.name} ({existing_admin.email})."
        )

    admin = User(
        college_id=college.id,
        role=UserRole.ADMIN,
        email=normalized_email,
        full_name=full_name.strip() or "College Administrator",
        status=UserStatus.ACTIVE,
    )
    admin.set_password(password)
    db.session.add(admin)
    db.session.flush()

    record_audit_event(
        college_id=college.id,
        actor_user_id=admin.id,
        action="admin.initial_bootstrap",
        target_type="user",
        target_id=admin.id,
        metadata={"email": normalized_email},
    )
    db.session.commit()
    return admin
