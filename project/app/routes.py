from . import app, db
from flask import render_template, flash, redirect, url_for
from sqlalchemy as sa
from sqlalchemy import text
from .forms import LoginForm
from werkzeug.security import generate_password_hash
from .forms import RegistrationForm
from flask_login import current_user, login_user
    from .models import User



@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        return redirect(url_for("login"))
    return render_template("register.html", title="Register", form=form)


@app.route("/")
@app.route("/index")
def index():
    user = {"username": "Erick"}
    posts = [
        {"author": {"username": "John"}, "body": "Beautiful day in Portland!"},
        {"author": {"username": "Susan"}, "body": "The movie was good!"},
    ]
    return render_template("index.html", title="home", user=user, posts=posts)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = db.sesion.scalar(
            sa.select(User).where(User.username == form.username.data))
        if user is None or not user.check_password(form.password.data):
            flash("Invalid username or password")
            return redirect(url_for('login'))
        login_user(user, remember=form.remember_me.data)
        return redirect(url_for("index"))
    return render_template("login.html", title="Sign In", form=form)


@app.route("logout")

@app.get("/db-check")
def db_check():
    with db.engine.connect() as conn:
        results = conn.execute(text("SELECT 1")).scalar_one()
        return {"database connected": results == 1}
