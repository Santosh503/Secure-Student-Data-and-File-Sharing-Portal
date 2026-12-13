from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional, ValidationError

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


class TeacherAccountEditForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(max=120)])
    email = StringField(
        "University email",
        validators=[DataRequired(), Email(), Length(max=255), validate_university_email],
    )
    password = PasswordField(
        "New password",
        validators=[Optional(), Length(min=12, message="Use at least 12 characters.")],
    )
    submit = SubmitField("Save changes")
