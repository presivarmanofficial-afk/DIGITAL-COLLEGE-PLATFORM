# Digital College Platform

A production-oriented digital campus platform initially built for **Sengunthar Engineering College**, architected as a modular Flask monolith with strict role-based access control and multi-college tenant isolation (`college_id`) for future expansion.

## Current Status: Phase 1 — Working Skeleton

Implemented in Phase 1:
- Modular Flask Application Factory (`app/__init__.py`) and environment-driven configuration (`app/config.py`)
- SQLite local development database with PostgreSQL / Supabase compatibility (`DATABASE_URL`)
- Database migrations via `Flask-Migrate` (Alembic) and foundational tenant-scoped ORM models (`College`, `Department`, `AcademicYear`, `Section`, `PlatformSetting`, `User`, `TeacherProfile`, `TeacherInvitationKey`, `StudentRoster`, `StudentProfile`, `AuditLog`)
- Public responsive landing page (`/`) with zero private data exposure
- Premium light-theme UI system (`#F8F7F2`, `#FFFFFF`, `#192B45`, `#C5A46D`, `#3D9970`, `#E8E7E1`) with reduced-motion accessibility support
- Three-role login selector (`/auth/login`) and dedicated interfaces for Administrator, Teacher, and Student login/registration and password recovery preview
- Separate role-guarded dashboards (`/admin/dashboard`, `/teacher/dashboard`, `/student/dashboard`), responsive navigation, CSRF protection, security headers, and themed error/empty states
- CLI commands for seeding the default college (`flask seed-college`) and securely creating the initial administrator (`flask seed-admin`)

Pending in Upcoming Phases:
- **Phase 2**: Full invitation-key redemption, student roster + single-use activation code verification, email-based password recovery
- **Phase 3–7**: Departments/sections CRUD, groups & real-time Socket.IO text chat, per-hour attendance, CIA 1/2 & semester results, timetable, notice board, Student Radar, discipline management
- **Phase 8**: AI Teacher Assistant & Pandas/OpenPyXL spreadsheet import preview

## Local Setup

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
copy .env.example .env

# 4. Initialize / apply database migrations and seed Sengunthar Engineering College
$env:FLASK_APP = "wsgi.py"
flask db upgrade
flask seed-college

# 5. Create the single initial College Administrator
flask seed-admin

# 6. Run development server
python run.py
```

## Running Tests

```powershell
pytest -v
```
