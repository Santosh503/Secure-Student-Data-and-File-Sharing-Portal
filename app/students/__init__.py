from flask import Blueprint

students_bp = Blueprint("students", __name__)

from app.students import routes

__all__ = ["students_bp", "routes"]
