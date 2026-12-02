from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, InputRequired, EqualTo
from werkzeug.security import generate_password_hash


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


class ChangePassword(FlaskForm):
    password = PasswordField(
        "New Password",
        [InputRequired(), EqualTo("confirm", message="Passwords must match")],
    )
    confirm = PasswordField("Repeat Password")
