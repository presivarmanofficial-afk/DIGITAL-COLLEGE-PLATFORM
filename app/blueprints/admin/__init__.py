"""College Administrator blueprint (Phase 1 dashboard skeleton & RBAC)."""

from flask import Blueprint, render_template
from flask_login import current_user

from app.models.college import Department, PlatformSetting
from app.models.user import StudentRoster, TeacherInvitationKey, User, UserRole
from app.security.decorators import role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@role_required(UserRole.ADMIN)
def dashboard():
    """Administrator overview displaying genuine database counts and configuration status."""
    cid = current_user.college_id
    stats = {
        "departments": Department.query.filter_by(college_id=cid, is_active=True).count(),
        "teachers": User.query.filter_by(college_id=cid, role=UserRole.TEACHER, is_deleted=False).count(),
        "students": User.query.filter_by(college_id=cid, role=UserRole.STUDENT, is_deleted=False).count(),
        "roster_entries": StudentRoster.query.filter_by(college_id=cid).count(),
        "active_keys": TeacherInvitationKey.query.filter_by(college_id=cid, is_used=False).count(),
    }
    settings = PlatformSetting.query.filter_by(college_id=cid).order_by(PlatformSetting.setting_key).all()
    return render_template("admin/dashboard.html", stats=stats, settings=settings, active_nav="overview")


@admin_bp.route("/module/<string:section>")
@role_required(UserRole.ADMIN)
def module_placeholder(section: str):
    """Consistent Phase 1 empty-state view for upcoming admin modules."""
    titles = {
        "teachers": ("Faculty & Invitation Keys", "Phase 2–3"),
        "students": ("Student Roster & Activation Codes", "Phase 2–3"),
        "departments": ("Departments, Years & Sections", "Phase 3"),
        "notices": ("College Notice Board Governance", "Phase 5"),
        "discipline": ("Discipline & Account Lifecycle", "Phase 7"),
        "settings": ("Configurable Academic Rules", "Phase 3 & 5"),
    }
    title, target_phase = titles.get(section, ("Administration Module", "Upcoming Phase"))
    return render_template(
        "shared/module_skeleton.html",
        page_title=title,
        target_phase=target_phase,
        active_nav=section,
    )
