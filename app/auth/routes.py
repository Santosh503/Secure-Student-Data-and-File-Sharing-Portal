from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_user, logout_user

from app.auth import auth_bp
from app.auth.forms import LoginForm, RegistrationForm
from app.extensions import db
from app.models import Student, User


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboards.index"))
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and user.is_active and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            return redirect(url_for("dashboards.index"))
        flash("The email or password is incorrect.", "danger")
    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboards.index"))
    form = RegistrationForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        student_number = form.student_number.data.strip()
        if User.query.filter_by(email=email).first() or Student.query.filter_by(email=email).first():
            form.email.errors.append("An account already uses this email address.")
        elif Student.query.filter_by(student_number=student_number).first():
            form.student_number.errors.append("That student number is already registered.")
        else:
            user = User(
                name=f"{form.first_name.data.strip()} {form.last_name.data.strip()}",
                email=email,
                role=User.ROLE_STUDENT,
            )
            user.set_password(form.password.data)
            student = Student(
                student_number=student_number,
                first_name=form.first_name.data.strip(),
                last_name=form.last_name.data.strip(),
                email=email,
                department=form.department.data.strip(),
                program=form.program.data.strip(),
                semester=form.semester.data,
                user=user,
            )
            db.session.add(user)
            db.session.add(student)
            db.session.commit()
            flash("Your student account is ready. Sign in to continue.", "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    if current_user.is_authenticated:
        logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("auth.login"))
