"""Authentication blueprint: role selector, login portals, and registration structures."""

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import limiter
from app.models.college import College, Department
from app.security.decorators import dashboard_endpoint_for_role, redirect_if_authenticated
from app.services.auth_service import (
    authenticate_admin,
    authenticate_student,
    authenticate_teacher,
    complete_login,
    complete_logout,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login")
@redirect_if_authenticated
def login_selector():
    """Three-role authentication gateway."""
    return render_template("auth/selector.html")


@auth_bp.route("/login/admin", methods=["GET", "POST"])
@redirect_if_authenticated
@limiter.limit("12 per minute", methods=["POST"])
def admin_login():
    """Dedicated College Administrator sign-in portal."""
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))
        user, error = authenticate_admin(email, password)
        if user:
            complete_login(user, remember=remember)
            flash("Welcome back to the Administration Console.", "success")
            return redirect(url_for("admin.dashboard"))
        flash(error or "Authentication failed.", "error")

    return render_template("auth/admin_login.html")


@auth_bp.route("/login/teacher", methods=["GET", "POST"])
@redirect_if_authenticated
@limiter.limit("15 per minute", methods=["POST"])
def teacher_login():
    """Dedicated Teacher sign-in portal."""
    if request.method == "POST":
        identifier = request.form.get("identifier", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))
        user, error = authenticate_teacher(identifier, password)
        if user:
            complete_login(user, remember=remember)
            flash("Signed in to your Faculty Workspace.", "success")
            return redirect(url_for("teacher.dashboard"))
        flash(error or "Authentication failed.", "error")

    return render_template("auth/teacher_login.html")


@auth_bp.route("/register/teacher", methods=["GET", "POST"])
@redirect_if_authenticated
def teacher_register():
    """Teacher registration interface structure (single-use invitation keys activate in Phase 2)."""
    college = College.query.filter_by(
        code=current_app.config["DEFAULT_COLLEGE_CODE"]
    ).first()
    departments = (
        Department.query.filter_by(college_id=college.id, is_active=True)
        .order_by(Department.name.asc())
        .all()
        if college
        else []
    )

    if request.method == "POST":
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        if password != confirm_password:
            flash("Password and Confirm Password do not match.", "error")
        else:
            flash(
                "Phase 1 skeleton preview: Single-use invitation key verification and "
                "faculty account creation will be activated in Phase 2.",
                "info",
            )

    return render_template("auth/teacher_register.html", departments=departments)


@auth_bp.route("/login/student", methods=["GET", "POST"])
@redirect_if_authenticated
@limiter.limit("15 per minute", methods=["POST"])
def student_login():
    """Dedicated Student sign-in portal."""
    if request.method == "POST":
        reg_number = request.form.get("registration_number", "")
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))
        user, error = authenticate_student(reg_number, password)
        if user:
            complete_login(user, remember=remember)
            flash("Signed in to your Student Hub.", "success")
            return redirect(url_for("student.dashboard"))
        flash(error or "Authentication failed.", "error")

    return render_template("auth/student_login.html")


@auth_bp.route("/register/student", methods=["GET", "POST"])
@redirect_if_authenticated
def student_register():
    """Student registration interface structure (roster + activation code verification in Phase 2)."""
    if request.method == "POST":
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        if password != confirm_password:
            flash("Password and Confirm Password do not match.", "error")
        else:
            flash(
                "Phase 1 skeleton preview: College roster matching and single-use "
                "activation code verification will be activated in Phase 2.",
                "info",
            )

    return render_template("auth/student_register.html")


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
@redirect_if_authenticated
def forgot_password():
    """Password recovery interface structure (email delivery deferred to Phase 2)."""
    role_hint = request.args.get("role", "student")
    if request.method == "POST":
        flash(
            "Email-based password recovery is scheduled for Phase 2. "
            "No recovery email was sent in this Phase 1 skeleton.",
            "info",
        )
    return render_template("auth/forgot_password.html", role_hint=role_hint)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Terminate the current authenticated session."""
    complete_logout(current_user)
    flash("You have been signed out securely.", "success")
    return redirect(url_for("auth.login_selector"))


@auth_bp.route("/dashboard")
@login_required
def role_home():
    """Route authenticated user to their role-appropriate dashboard."""
    return redirect(url_for(dashboard_endpoint_for_role(current_user.role)))
