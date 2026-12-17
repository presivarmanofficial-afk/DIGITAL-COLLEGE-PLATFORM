"""Teacher blueprint (Phase 1 dashboard skeleton & RBAC)."""

from flask import Blueprint, render_template
from flask_login import current_user

from app.models.user import UserRole
from app.security.decorators import role_required

teacher_bp = Blueprint("teacher", __name__, url_prefix="/teacher")


@teacher_bp.route("/dashboard")
@role_required(UserRole.TEACHER)
def dashboard():
    """Faculty dashboard skeleton showing profile & admin-assigned capability status."""
    profile = current_user.teacher_profile
    return render_template("teacher/dashboard.html", profile=profile, active_nav="overview")


@teacher_bp.route("/module/<string:section>")
@role_required(UserRole.TEACHER)
def module_placeholder(section: str):
    """Consistent Phase 1 empty-state view for upcoming teacher modules."""
    titles = {
        "groups": ("Student Groups & Real-Time Chat", "Phase 3–4"),
        "attendance": ("Per-Hour Subject Attendance", "Phase 5"),
        "marks": ("CIA 1, CIA 2 & Semester Marks", "Phase 5"),
        "notices": ("Notice Board Publishing", "Phase 5"),
        "discipline": ("Student Discipline & Suspensions", "Phase 7"),
    }
    title, target_phase = titles.get(section, ("Faculty Module", "Upcoming Phase"))
    return render_template(
        "shared/module_skeleton.html",
        page_title=title,
        target_phase=target_phase,
        active_nav=section,
    )
