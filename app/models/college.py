"""Institutional structure and college-configurable settings models."""

from app.extensions import db
from app.models.mixins import TenantMixin, TimestampMixin


class College(TimestampMixin, db.Model):
    """Top-level institution tenant (initially Sengunthar Engineering College)."""

    __tablename__ = "colleges"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(180), nullable=False)
    code = db.Column(db.String(32), nullable=False, unique=True, index=True)
    slug = db.Column(db.String(64), nullable=False, unique=True, index=True)
    timezone = db.Column(db.String(64), nullable=False, default="Asia/Kolkata")
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    departments = db.relationship("Department", back_populates="college", lazy="dynamic")
    academic_years = db.relationship("AcademicYear", back_populates="college", lazy="dynamic")
    settings = db.relationship("PlatformSetting", back_populates="college", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<College {self.code}: {self.name}>"


class Department(TimestampMixin, TenantMixin, db.Model):
    """Academic department belonging to a college."""

    __tablename__ = "departments"
    __table_args__ = (
        db.UniqueConstraint("college_id", "code", name="uq_department_college_code"),
    )

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(24), nullable=False, index=True)
    name = db.Column(db.String(150), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    college = db.relationship("College", back_populates="departments")
    sections = db.relationship("Section", back_populates="department", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<Department {self.code}>"


class AcademicYear(TimestampMixin, TenantMixin, db.Model):
    """Academic year cohort (e.g., 2026-2027)."""

    __tablename__ = "academic_years"
    __table_args__ = (
        db.UniqueConstraint("college_id", "label", name="uq_academic_year_college_label"),
    )

    id = db.Column(db.Integer, primary_key=True)
    label = db.Column(db.String(32), nullable=False)
    is_current = db.Column(db.Boolean, nullable=False, default=False)

    college = db.relationship("College", back_populates="academic_years")
    sections = db.relationship("Section", back_populates="academic_year", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<AcademicYear {self.label}>"


class Section(TimestampMixin, TenantMixin, db.Model):
    """Class section within a department and academic year (e.g., CSE-A)."""

    __tablename__ = "sections"
    __table_args__ = (
        db.UniqueConstraint(
            "college_id",
            "department_id",
            "academic_year_id",
            "name",
            name="uq_section_dept_year_name",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    academic_year_id = db.Column(
        db.Integer, db.ForeignKey("academic_years.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name = db.Column(db.String(32), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    department = db.relationship("Department", back_populates="sections")
    academic_year = db.relationship("AcademicYear", back_populates="sections")

    def __repr__(self) -> str:
        return f"<Section {self.name}>"


class PlatformSetting(TimestampMixin, TenantMixin, db.Model):
    """
    Admin-configurable college rules and thresholds.

    Stores attendance thresholds, CIA maximum marks, grading schemes, and
    student activation code expiry periods without hardcoding academic policy.
    """

    __tablename__ = "platform_settings"
    __table_args__ = (
        db.UniqueConstraint("college_id", "setting_key", name="uq_setting_college_key"),
    )

    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(80), nullable=False, index=True)
    setting_value_json = db.Column(db.JSON, nullable=False, default=dict)
    description = db.Column(db.String(255), nullable=True)
    updated_by_user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    college = db.relationship("College", back_populates="settings")

    def __repr__(self) -> str:
        return f"<PlatformSetting {self.setting_key}>"
