import click
from flask import Flask, redirect, render_template, url_for
from flask_login import current_user
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from config import Config
from app.extensions import csrf, db, login_manager, migrate


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    from app import models
    from app.auth import auth_bp
    from app.dashboards import dashboards_bp
    from app.students import students_bp
    from app.admin import admin_bp
    from app.files import files_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboards_bp)
    app.register_blueprint(students_bp, url_prefix="/students")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(files_bp, url_prefix="/files")

    @login_manager.user_loader
    def load_user(user_id):
        try:
            user = db.session.get(models.User, int(user_id))
        except (TypeError, ValueError):
            return None
        return user if user and user.is_active else None

    @app.route("/")
    def home():
        if current_user.is_authenticated:
            return redirect(url_for("dashboards.index"))
        return redirect(url_for("auth.login"))

    @app.route("/db-test")
    def db_test():
        try:
            db.session.execute(text("SELECT 1"))
            return {
                "message": "PostgreSQL connected successfully!",
                "status": "success"
            }
        except SQLAlchemyError:
            app.logger.exception("Database connection failed")
            return {"message": "Database connection failed"}, 500

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), error.code or 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), error.code or 404

    @app.cli.command("init-db")
    def init_db():
        """Create database tables for a new installation."""
        with app.app_context():
            db.create_all()
        click.echo("Database tables created.")

    @app.cli.command("create-admin")
    def create_admin():
        """Create the first administrator account."""
        from email_validator import EmailNotValidError, validate_email

        from app.auth.forms import UNIVERSITY_EMAIL_DOMAIN
        from app.models import User

        email = click.prompt("Administrator email").strip()
        try:
            email = validate_email(email, check_deliverability=False).normalized.lower()
        except EmailNotValidError as error:
            raise click.ClickException("Enter a valid administrator email address.") from error
        if not email.endswith(f"@{UNIVERSITY_EMAIL_DOMAIN}"):
            raise click.ClickException(
                f"Use a Kathmandu University email ending in @{UNIVERSITY_EMAIL_DOMAIN}."
            )
        if User.query.filter_by(role=User.ROLE_ADMIN).first():
            raise click.ClickException("An administrator account already exists.")
        if User.query.filter_by(email=email).first():
            raise click.ClickException("An account with that email already exists.")
        name = click.prompt("Administrator name").strip()
        if not name:
            raise click.ClickException("Administrator name cannot be empty.")
        password = click.prompt("Password", hide_input=True, confirmation_prompt=True)
        if len(password) < 12:
            raise click.ClickException("Password must contain at least 12 characters.")
        user = User(name=name, email=email, role=User.ROLE_ADMIN)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Administrator account created for {email}.")

    return app