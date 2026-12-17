"""Flask CLI commands for database seeding and secure admin setup."""

import getpass
import os

import click
from flask import current_app

from app.services.bootstrap_service import create_initial_admin, ensure_default_college


def register_cli_commands(app) -> None:
    """Attach custom management commands to the Flask application."""

    @app.cli.command("seed-college")
    def seed_college_command():
        """Seed the initial college tenant, departments, and default settings."""
        college = ensure_default_college(
            name=current_app.config["DEFAULT_COLLEGE_NAME"],
            code=current_app.config["DEFAULT_COLLEGE_CODE"],
            timezone_name=current_app.config["COLLEGE_TIMEZONE"],
        )
        click.echo(f"Seeded college: {college.name} ({college.code})")

    @app.cli.command("seed-admin")
    @click.option("--email", default=None, help="Administrator email address.")
    @click.option("--name", default=None, help="Administrator full name.")
    def seed_admin_command(email: str | None, name: str | None):
        """Securely create the single initial College Administrator account."""
        college = ensure_default_college(
            name=current_app.config["DEFAULT_COLLEGE_NAME"],
            code=current_app.config["DEFAULT_COLLEGE_CODE"],
            timezone_name=current_app.config["COLLEGE_TIMEZONE"],
        )

        admin_email = email or os.environ.get("INITIAL_ADMIN_EMAIL") or click.prompt("Admin Email")
        admin_name = (
            name
            or os.environ.get("INITIAL_ADMIN_NAME")
            or click.prompt("Full Name", default="College Administrator")
        )
        admin_password = os.environ.get("INITIAL_ADMIN_PASSWORD")
        if not admin_password:
            admin_password = getpass.getpass("Admin Password (min 8 chars): ")
            confirm = getpass.getpass("Confirm Password: ")
            if admin_password != confirm:
                raise click.ClickException("Passwords do not match.")

        try:
            admin = create_initial_admin(
                college=college,
                email=admin_email,
                password=admin_password,
                full_name=admin_name,
            )
        except (ValueError, RuntimeError) as exc:
            raise click.ClickException(str(exc)) from exc

        click.echo(f"Initial administrator created: {admin.email} for {college.name}")
