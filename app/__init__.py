from flask import Flask
from sqlalchemy import text

from config import Config
from app.extensions import db, migrate


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    @app.route("/")
    def home():
        return {
            "message": "Secure Student Data & File Sharing Portal",
            "status": "Backend is running"
        }

    @app.route("/db-test")
    def db_test():
        try:
            db.session.execute(text("SELECT 1"))
            return {
                "message": "PostgreSQL connected successfully!",
                "status": "success"
            }
        except Exception:
            app.logger.exception("Database connection failed")
            return {"message": "Database connection failed"}, 500

    return app