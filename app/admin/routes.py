from flask import abort, flash, redirect, render_template, url_for

from app.admin import admin_bp
from app.auth.forms import TeacherAccountEditForm, TeacherAccountForm
from app.decorators import roles_required
from app.extensions import db
from app.models import Student, User


@admin_bp.route("/student-data")
@roles_required(User.ROLE_ADMIN)
def student_data():
    students = db.session.execute(
        db.select(Student).order_by(Student.last_name.asc(), Student.first_name.asc())
    ).scalars().all()
    return render_template(
        "admin/student_data.html",
        students=students,
        active_page="student_data",
    )


@admin_bp.route("/users", methods=["GET", "POST"])
@roles_required(User.ROLE_ADMIN)
def users():
    form = TeacherAccountForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if User.query.filter_by(email=email).first():
            form.email.errors.append("An account already uses this email address.")
        else:
            teacher = User(
                name=form.name.data.strip(),
                email=email,
                role=User.ROLE_TEACHER,
            )
            teacher.set_password(form.password.data)
            db.session.add(teacher)
            db.session.commit()
            flash("Teacher account created successfully.", "success")
            return redirect(url_for("admin.users"))
    teachers = db.session.execute(
        db.select(User).where(User.role == User.ROLE_TEACHER).order_by(User.name.asc())
    ).scalars().all()
    return render_template(
        "admin/users.html",
        form=form,
        teachers=teachers,
        active_page="users",
    )


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@roles_required(User.ROLE_ADMIN)
def delete_teacher(user_id):
    teacher = db.get_or_404(User, user_id)
    if teacher.role != User.ROLE_TEACHER:
        abort(404)
    teacher_name = teacher.name
    db.session.delete(teacher)
    db.session.commit()
    flash(f"Teacher account for {teacher_name} was deleted.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>")
@roles_required(User.ROLE_ADMIN)
def teacher_detail(user_id):
    teacher = db.get_or_404(User, user_id)
    if teacher.role != User.ROLE_TEACHER:
        abort(404)
    return render_template(
        "admin/teacher_detail.html",
        teacher=teacher,
        active_page="users",
    )


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@roles_required(User.ROLE_ADMIN)
def edit_teacher(user_id):
    teacher = db.get_or_404(User, user_id)
    if teacher.role != User.ROLE_TEACHER:
        abort(404)
    form = TeacherAccountEditForm(obj=teacher)
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != teacher.id:
            form.email.errors.append("An account already uses this email address.")
        else:
            teacher.name = form.name.data.strip()
            teacher.email = email
            if form.password.data:
                teacher.set_password(form.password.data)
            db.session.commit()
            flash("Teacher account updated successfully.", "success")
            return redirect(url_for("admin.users"))
    return render_template(
        "admin/teacher_form.html",
        form=form,
        teacher=teacher,
        active_page="users",
    )


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["POST"])
@roles_required(User.ROLE_ADMIN)
def toggle_teacher_status(user_id):
    teacher = db.get_or_404(User, user_id)
    if teacher.role != User.ROLE_TEACHER:
        abort(404)
    teacher.active = not teacher.active
    db.session.commit()
    status = "activated" if teacher.active else "deactivated"
    flash(f"{teacher.name} has been {status}.", "success")
    return redirect(url_for("admin.users"))
