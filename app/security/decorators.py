"""Role-based access control and session guard decorators."""

from functools import wraps

from flask import abort, redirect, url_for
from flask_login import current_user, login_required

from app.models.user import UserRole


def dashboard_endpoint_for_role(role: str) -> str:
    """Return the landing dashboard endpoint for a given user role."""
    mapping = {
        UserRole.ADMIN: "admin.dashboard",
        UserRole.TEACHER: "teacher.dashboard",
        UserRole.STUDENT: "student.dashboard",
    }
    return mapping.get(role, "public.landing")


def role_required(*allowed_roles: str):
    """
    Ensure the user is authenticated, active, and holds one of allowed_roles.

    Cross-role access attempts return HTTP 403 rather than silently redirecting.
    """

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapped(*args, **kwargs):
            if not current_user.is_active:
                abort(403)
            if current_user.role not in allowed_roles:
                abort(403)
            return view_func(*args, **kwargs)

        return wrapped

    return decorator


def redirect_if_authenticated(view_func):
    """Redirect authenticated users to their role dashboard."""

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if current_user.is_authenticated:
            return redirect(url_for(dashboard_endpoint_for_role(current_user.role)))
        return view_func(*args, **kwargs)

    return wrapped
