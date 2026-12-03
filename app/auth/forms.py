from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectChoice, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

UNIVERSITY_EMAIL_DOMAIN = "kusoed.edu.np"


def validate_university_email(_form, field):
    if not field.data.strip().lower().endswith(f"@{UNIVERSITY_EMAIL_DOMAIN}"):
        raise ValidationError(
            f"Use your Kathmandu University email ending in @{UNIVERSITY_EMAIL_DOMAIN}."
        )


class LoginForm(FlaskForm):
    email = StringField("Email address", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Keep me signed in")
    submit = SubmitField("Sign in")


class RegistrationForm(FlaskForm):
    first_name = StringField("First name", validators=[DataRequired(), Length(max=80)])
    last_name = StringField("Last name", validators=[DataRequired(), Length(max=80)])
    student_number = StringField("Student number", validators=[DataRequired(), Length(max=40)])
    email = StringField(
        "University email",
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
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=12, message="Use at least 12 characters.")],
    )
    confirm_password = PasswordField(
        "Confirm password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create student account")


class TeacherAccountForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(max=120)])
    email = StringField(
        "University email",
        validators=[DataRequired(), Email(), Length(max=255), validate_university_email],
    )
    password = PasswordField(
        "Temporary password",
        validators=[DataRequired(), Length(min=12, message="Use at least 12 characters.")],
    )
    submit = SubmitField("Create teacher account")
