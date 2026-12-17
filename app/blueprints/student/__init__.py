"""Student blueprint (Phase 1 dashboard skeleton & RBAC)."""

from flask import Blueprint, render_template
from flask_login import current_user

from app.models.user import UserRole
from app.security.decorators import role_required

student_bp = Blueprint("student", __name__, url_prefix="/student")


@student_bp.route("/dashboard")
@role_required(UserRole.STUDENT)
def dashboard():
    """Personal Student Hub skeleton with honest database-backed empty states."""
    profile = current_user.student_profile
    return render_template("student/dashboard.html", profile=profile, active_nav="overview")


@student_bp.route("/module/<string:section>")
@role_required(UserRole.STUDENT)
def module_placeholder(section: str):
    """Consistent Phase 1 empty-state view for upcoming student modules."""
    titles = {
        "attendance": ("Subject-Wise Attendance", "Phase 5"),
        "cia": ("CIA 1 & CIA 2 Performance", "Phase 5"),
        "results": ("Semester Results & SGPA/CGPA", "Phase 5"),
        "timetable": ("Weekly Class Timetable", "Phase 5"),
        "groups": ("My Groups & Chat", "Phase 3–4"),
        "radar": ("Student Radar Alert Centre", "Phase 6"),
        "notices": ("Digital Notice Board", "Phase 5"),
        "discipline": ("Disciplinary Records", "Phase 7"),
    }
    title, target_phase = titles.get(section, ("Student Module", "Upcoming Phase"))
    return render_template(
        "shared/module_skeleton.html",
        page_title=title,
        target_phase=target_phase,
        active_nav=section,
    )
