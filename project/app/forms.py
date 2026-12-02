from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField
from wtforms.validators import DataRequired, InputRequired, EqualTo, ValidationError
from werkzeug.security import generate_password_hash
from .models import User
from . import db
import sqlalchemy as sa


class FranchiseForm(FlaskForm):
    franchise = SelectField(
        "Franchise", validators=[DataRequired(message="franchise required")]
    )
    submit = SubmitField("Select franchise")


class LoginForm(FlaskForm):
    username = StringField(
        "Username", validators=[DataRequired(message="Username required")]
    )
    password = PasswordField(
        "Password", validators=[DataRequired(message="Password required")]
    )
    remember_me = BooleanField("Remember Me")
    submit = SubmitField("Sign In")


#   def validate_login(field, field):


class RegistrationForm(FlaskForm):
    username = StringField(
        "Username", validators=[DataRequired(message="Username required")]
    )
    password = PasswordField(
        "Password",
        [InputRequired(), EqualTo("confirm", message="Password must required")],
    )
    confirm = PasswordField("Repeat Passowrd")
    remember_me = BooleanField("Remember Me")
    submit = SubmitField("Sign In")

    def validate_username(self, username):
        user = db.session.scalar(sa.select(User).where(User.username == username.data))
        if user is not None:
            raise ValidationError("username taken use a different one")


class ChangePassword(FlaskForm):
    password = PasswordField(
        "New Password",
        [InputRequired(), EqualTo("confirm", message="Passwords must match")],
    )
    confirm = PasswordField("Repeat Password")
