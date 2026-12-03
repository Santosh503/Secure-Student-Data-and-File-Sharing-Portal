from flask import Blueprint

dashboards_bp = Blueprint("dashboards", __name__)

from app.dashboards import routes

__all__ = ["dashboards_bp", "routes"]
