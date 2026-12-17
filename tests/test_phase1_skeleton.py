"""Phase 1 skeleton verification tests: public pages, auth UI, RBAC, and DB rules."""

import pytest

from app.extensions import db
from app.models.college import PlatformSetting
from app.models.governance import AuditLog
from app.services.bootstrap_service import create_initial_admin


def test_landing_and_health(client, seeded_college):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Sengunthar Engineering College" in resp.data
    # Never expose private student or teacher identifiers publicly
    assert b"612321104001" not in resp.data
    assert b"faculty@sec.edu" not in resp.data

    health = client.get("/health")
    assert health.status_code == 200
    assert health.get_json()["database"] == "connected"


def test_auth_pages_render_and_include_csrf(app, client, seeded_college):
    app.config["WTF_CSRF_ENABLED"] = True
    selector_resp = client.get("/auth/login")
    assert selector_resp.status_code == 200
    assert b"Choose your campus portal" in selector_resp.data

    form_routes = [
        "/auth/login/admin",
        "/auth/login/teacher",
        "/auth/register/teacher",
        "/auth/login/student",
        "/auth/register/student",
        "/auth/forgot-password",
    ]
    for route in form_routes:
        resp = client.get(route)
        assert resp.status_code == 200, f"Failed rendering {route}"
        assert b"csrf_token" in resp.data

    # Missing CSRF token on POST must be rejected
    blocked = client.post(
        "/auth/login/admin",
        data={"email": "admin@sec.edu", "password": "AdminPassword123!"},
    )
    assert blocked.status_code == 400


def test_unauthenticated_dashboards_redirect(client, seeded_college):
    for url in ("/admin/dashboard", "/teacher/dashboard", "/student/dashboard"):
        resp = client.get(url, follow_redirects=False)
        assert resp.status_code == 302
        assert "/auth/login" in resp.headers["Location"]


def test_admin_login_and_rbac_isolation(client, seeded_college):
    resp = client.post(
        "/auth/login/admin",
        data={"email": "admin@sec.edu", "password": "AdminPassword123!"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/admin/dashboard" in resp.headers["Location"]

    assert client.get("/admin/dashboard").status_code == 200
    # Cross-role URL tampering must return 403
    assert client.get("/teacher/dashboard").status_code == 403
    assert client.get("/student/dashboard").status_code == 403


def test_teacher_login_by_employee_id_and_rbac(client, seeded_college):
    resp = client.post(
        "/auth/login/teacher",
        data={"identifier": "SEC-CSE-01", "password": "TeacherPass123!"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/teacher/dashboard" in resp.headers["Location"]

    assert client.get("/teacher/dashboard").status_code == 200
    assert client.get("/admin/dashboard").status_code == 403
    assert client.get("/student/dashboard").status_code == 403


def test_student_login_and_rbac_isolation(client, seeded_college):
    # Student credentials must not work on Admin portal
    wrong_portal = client.post(
        "/auth/login/admin",
        data={"email": "karthik@sec.edu", "password": "StudentPass123!"},
    )
    assert wrong_portal.status_code == 200
    assert b"Invalid administrator credentials" in wrong_portal.data

    resp = client.post(
        "/auth/login/student",
        data={"registration_number": "612321104001", "password": "StudentPass123!"},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert "/student/dashboard" in resp.headers["Location"]

    assert client.get("/student/dashboard").status_code == 200
    assert client.get("/admin/dashboard").status_code == 403
    assert client.get("/teacher/dashboard").status_code == 403


def test_single_initial_admin_enforced_and_audited(seeded_college):
    with pytest.raises(RuntimeError):
        create_initial_admin(
            college=seeded_college["college"],
            email="second-admin@sec.edu",
            password="AnotherPassword123!",
            full_name="Rogue Admin",
        )

    audit = AuditLog.query.filter_by(action="admin.initial_bootstrap").first()
    assert audit is not None
    assert PlatformSetting.query.filter_by(
        college_id=seeded_college["college"].id,
        setting_key="academic_thresholds",
    ).first() is not None


def test_logout_and_404_error_page(client, seeded_college):
    client.post(
        "/auth/login/student",
        data={"registration_number": "612321104001", "password": "StudentPass123!"},
    )
    out = client.post("/auth/logout", follow_redirects=False)
    assert out.status_code == 302
    assert client.get("/student/dashboard", follow_redirects=False).status_code == 302

    missing = client.get("/non-existent-campus-page")
    assert missing.status_code == 404
    assert b"Page Not Found" in missing.data
