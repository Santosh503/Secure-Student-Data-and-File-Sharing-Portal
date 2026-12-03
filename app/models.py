from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db


class User(UserMixin, db.Model):
    ROLE_ADMIN = "administrator"
    ROLE_TEACHER = "teacher"
    ROLE_STUDENT = "student"
    ROLES = (ROLE_ADMIN, ROLE_TEACHER, ROLE_STUDENT)

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('administrator', 'teacher', 'student')",
            name="valid_user_role",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(165), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_STUDENT)
    active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    student_record = db.relationship("Student", back_populates="user", uselist=False)

    @property
    def is_active(self):
        if not self.active:
            return False
        if self.role == self.ROLE_STUDENT:
            return bool(self.student_record and self.student_record.active)
        return True

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_number = db.Column(db.String(40), unique=True, nullable=False, index=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    department = db.Column(db.String(120), nullable=False)
    program = db.Column(db.String(120), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=True)
    user = db.relationship("User", back_populates="student_record")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
