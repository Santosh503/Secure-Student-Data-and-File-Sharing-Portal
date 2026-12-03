from flask import abort, redirect, render_template, url_for
from flask_login import current_user
from sqlalchemy import func

from app.dashboards import dashboards_bp
from app.decorators import roles_required
from app.extensions import db
from app.models import Student, User


@dashboards_bp.route("/dashboard")
@roles_required(User.ROLE_ADMIN, User.ROLE_TEACHER, User.ROLE_STUDENT)
def index():
    endpoints = {
        User.ROLE_ADMIN: "dashboards.admin_dashboard",
        User.ROLE_TEACHER: "dashboards.teacher_dashboard",
        User.ROLE_STUDENT: "dashboards.student_dashboard",
    }
    return redirect(url_for(endpoints[current_user.role]))


@dashboards_bp.route("/dashboard/admin")
@roles_required(User.ROLE_ADMIN)
def admin_dashboard():
    stats = {
        "total_students": db.session.scalar(db.select(func.count(Student.id))) or 0,
        "active_students": db.session.scalar(
            db.select(func.count(Student.id)).where(Student.active.is_(True))
        )
        or 0,
        "teachers": db.session.scalar(
            db.select(func.count(User.id)).where(User.role == User.ROLE_TEACHER, User.active.is_(True))
        )
        or 0,
        "student_accounts": db.session.scalar(
            db.select(func.count(User.id)).where(User.role == User.ROLE_STUDENT, User.active.is_(True))
        )
        or 0,
    }
    recent_students = db.session.execute(
        db.select(Student).order_by(Student.created_at.desc(), Student.id.desc()).limit(5)
    ).scalars()
    return render_template(
        "dashboards/admin.html",
        stats=stats,
        recent_students=recent_students,
        active_page="dashboard",
    )


@dashboards_bp.route("/dashboard/teacher")
@roles_required(User.ROLE_TEACHER)
def teacher_dashboard():
    stats = {
        "total_students": db.session.scalar(db.select(func.count(Student.id))) or 0,
        "active_students": db.session.scalar(
            db.select(func.count(Student.id)).where(Student.active.is_(True))
        )
        or 0,
        "departments": db.session.scalar(
            db.select(func.count(func.distinct(Student.department))).where(Student.active.is_(True))
        )
        or 0,
    }
    recent_students = db.session.execute(
        db.select(Student)
        .where(Student.active.is_(True))
        .order_by(Student.created_at.desc(), Student.id.desc())
        .limit(5)
    ).scalars()
    return render_template(
        "dashboards/teacher.html",
        stats=stats,
        recent_students=recent_students,
        active_page="dashboard",
    )


@dashboards_bp.route("/dashboard/student")
@roles_required(User.ROLE_STUDENT)
def student_dashboard():
    student = current_user.student_record
    if student is None:
        abort(404)
    return render_template(
        "dashboards/student.html",
        student=student,
        active_page="dashboard",
    )
