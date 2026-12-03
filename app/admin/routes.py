from flask import flash, redirect, render_template, url_for

from app.admin import admin_bp
from app.auth.forms import TeacherAccountForm
from app.decorators import roles_required
from app.extensions import db
from app.models import User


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
