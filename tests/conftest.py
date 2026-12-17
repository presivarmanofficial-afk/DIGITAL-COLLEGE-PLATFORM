"""Pytest fixtures for Digital College Platform Phase 1 verification."""

import pytest

from app import create_app
from app.extensions import db
from app.models.college import AcademicYear, Department, Section
from app.models.user import StudentProfile, StudentRoster, TeacherProfile, User, UserRole, UserStatus
from app.services.bootstrap_service import create_initial_admin, ensure_default_college


@pytest.fixture()
def app():
    """Create an isolated in-memory application instance per test."""
    application = create_app("testing")
    application.config["WTF_CSRF_ENABLED"] = False

    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def seeded_college(app):
    """Seed Sengunthar Engineering College with one admin, one teacher, and one student."""
    college = ensure_default_college(
        name="Sengunthar Engineering College",
        code="SEC",
        timezone_name="Asia/Kolkata",
    )
    dept = Department.query.filter_by(college_id=college.id, code="CSE").first()
    year = AcademicYear(college_id=college.id, label="2026-2027", is_current=True)
    db.session.add(year)
    db.session.flush()

    section = Section(
        college_id=college.id,
        department_id=dept.id,
        academic_year_id=year.id,
        name="CSE-A",
    )
    db.session.add(section)
    db.session.flush()

    admin = create_initial_admin(
        college=college,
        email="admin@sec.edu",
        password="AdminPassword123!",
        full_name="Principal Admin",
    )

    teacher_user = User(
        college_id=college.id,
        role=UserRole.TEACHER,
        email="faculty@sec.edu",
        full_name="Prof. Anitha",
        status=UserStatus.ACTIVE,
    )
    teacher_user.set_password("TeacherPass123!")
    db.session.add(teacher_user)
    db.session.flush()

    teacher_profile = TeacherProfile(
        college_id=college.id,
        user_id=teacher_user.id,
        employee_id="SEC-CSE-01",
        department_id=dept.id,
        designation="Assistant Professor",
    )
    db.session.add(teacher_profile)

    roster = StudentRoster(
        college_id=college.id,
        registration_number="612321104001",
        full_name="Karthik S",
        department_id=dept.id,
        academic_year_id=year.id,
        section_id=section.id,
        is_claimed=True,
    )
    db.session.add(roster)
    db.session.flush()

    student_user = User(
        college_id=college.id,
        role=UserRole.STUDENT,
        email="karthik@sec.edu",
        full_name="Karthik S",
        status=UserStatus.ACTIVE,
    )
    student_user.set_password("StudentPass123!")
    db.session.add(student_user)
    db.session.flush()

    roster.claimed_by_user_id = student_user.id
    student_profile = StudentProfile(
        college_id=college.id,
        user_id=student_user.id,
        roster_id=roster.id,
        registration_number="612321104001",
        department_id=dept.id,
        academic_year_id=year.id,
        section_id=section.id,
        current_semester=5,
    )
    db.session.add(student_profile)
    db.session.commit()

    return {
        "college": college,
        "admin": admin,
        "teacher": teacher_user,
        "student": student_user,
    }
