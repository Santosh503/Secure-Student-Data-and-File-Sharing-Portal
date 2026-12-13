from flask import flash, redirect, render_template, request, url_for
from sqlalchemy import or_

from app.decorators import roles_required
from app.extensions import db
from app.models import Student, User
from app.students import students_bp
from app.students.forms import StudentForm


@students_bp.route("/")
@roles_required(User.ROLE_ADMIN, User.ROLE_TEACHER)
def list_students():
    search = request.args.get("q", "").strip()[:100]
    status = request.args.get("status", "all")
    query = Student.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Student.student_number.ilike(pattern),
                Student.first_name.ilike(pattern),
                Student.last_name.ilike(pattern),
                Student.email.ilike(pattern),
                Student.department.ilike(pattern),
                Student.program.ilike(pattern),
            )
        )
    if status == "active":
        query = query.filter(Student.active.is_(True))
    elif status == "inactive":
        query = query.filter(Student.active.is_(False))
    else:
        status = "all"
    students = query.order_by(Student.last_name.asc(), Student.first_name.asc()).paginate(
        page=request.args.get("page", 1, type=int),
        per_page=20,
        error_out=False,
    )
    return render_template(
        "students/list.html",
        students=students,
        search=search,
        status=status,
        active_page="students",
    )


@students_bp.route("/new", methods=["GET", "POST"])
@roles_required(User.ROLE_ADMIN)
def create_student():
    form = StudentForm(creating=True)
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User(
            name=f"{form.first_name.data.strip()} {form.last_name.data.strip()}",
            email=email,
            role=User.ROLE_STUDENT,
            active=form.active.data,
        )
        user.set_password(form.password.data)
        student = Student(
            student_number=form.student_number.data.strip(),
            first_name=form.first_name.data.strip(),
            last_name=form.last_name.data.strip(),
            email=email,
            department=form.department.data.strip(),
            program=form.program.data.strip(),
            semester=form.semester.data,
            active=form.active.data,
            user=user,
        )
        db.session.add(student)
        db.session.commit()
        flash("Student account created.", "success")
        return redirect(url_for("students.list_students"))
    return render_template(
        "students/form.html",
        form=form,
        heading="Add a student",
        active_page="students",
    )


@students_bp.route("/<int:student_id>")
@roles_required(User.ROLE_ADMIN, User.ROLE_TEACHER)
def student_detail(student_id):
    student = db.get_or_404(Student, student_id)
    return render_template(
        "students/detail.html",
        student=student,
        active_page="students",
    )


@students_bp.route("/<int:student_id>/edit", methods=["GET", "POST"])
@roles_required(User.ROLE_ADMIN)
def edit_student(student_id):
    student = db.get_or_404(Student, student_id)
    form = StudentForm(obj=student, student_id=student.id)
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        student.student_number = form.student_number.data.strip()
        student.first_name = form.first_name.data.strip()
        student.last_name = form.last_name.data.strip()
        student.email = email
        student.department = form.department.data.strip()
        student.program = form.program.data.strip()
        student.semester = form.semester.data
        student.active = form.active.data
        if student.user:
            student.user.name = student.full_name
            student.user.email = email
            student.user.active = form.active.data
            if form.password.data:
                student.user.set_password(form.password.data)
        db.session.commit()
        flash("Student record updated.", "success")
        return redirect(url_for("students.student_detail", student_id=student.id))
    return render_template(
        "students/form.html",
        form=form,
        heading="Edit student",
        active_page="students",
    )


@students_bp.route("/<int:student_id>/toggle-status", methods=["POST"])
@roles_required(User.ROLE_ADMIN)
def toggle_student_status(student_id):
    student = db.get_or_404(Student, student_id)
    student.active = not student.active
    db.session.commit()
    status = "activated" if student.active else "deactivated"
    flash(f"{student.full_name} has been {status}.", "success")
    return redirect(url_for("students.student_detail", student_id=student.id))
