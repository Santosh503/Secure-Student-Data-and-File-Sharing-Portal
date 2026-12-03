from flask_wtf import FlaskForm
from wtforms import BooleanField, SelectChoice, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length, ValidationError

from app.auth.forms import validate_university_email
from app.models import Student


class StudentForm(FlaskForm):
    student_number = StringField("Student number", validators=[DataRequired(), Length(max=40)])
    first_name = StringField("First name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last name", validators=[DataRequired(), Length(max=80)])
    email = StringField(
        "Email address",
        validators=[DataRequired(), Email(), Length(max=255), validate_university_email],
    )
    department = StringField("Department", validators=[DataRequired(), Length(max=120)])
    program = StringField("Program", validators=[DataRequired(), Length(max=120)])
    semester = SelectField(
        "Semester",
        choices=[SelectChoice(str(semester), f"Semester {semester}") for semester in range(1, 9)],
        coerce=int,
        validators=[DataRequired()],
    )
    active = BooleanField("Active student", default=True)
    submit = SubmitField("Save student")

    def __init__(self, *args, **kwargs):
        self.student_id = kwargs.pop("student_id", None)
        super().__init__(*args, **kwargs)

    def validate_student_number(self, field):
        query = Student.query.filter_by(student_number=field.data.strip())
        if self.student_id is not None:
            query = query.filter(Student.id != self.student_id)
        if query.first():
            raise ValidationError("That student number is already in use.")

    def validate_email(self, field):
        query = Student.query.filter_by(email=field.data.strip().lower())
        if self.student_id is not None:
            query = query.filter(Student.id != self.student_id)
        if query.first():
            raise ValidationError("A student record already uses this email address.")
