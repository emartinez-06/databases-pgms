from . import app, db
from flask import render_template, flash, redirect, url_for, request
import sqlalchemy as sa
from sqlalchemy import text
from .forms import FranchiseForm, LoginForm
from werkzeug.security import generate_password_hash
from .forms import RegistrationForm
from flask_login import current_user, login_user, login_required, logout_user
from .models import User, Franchise, Appearance, Person, Team
from urllib.parse import urlsplit


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("You are now a registered user!")
        return redirect(url_for("login"))
    return render_template("register.html", title="Register", form=form)


@app.route("/", methods=["GET", "POST"])
@app.route("/index", methods=["GET", "POST"])
@login_required
def index():
    form = FranchiseForm()
    franchises = db.session.execute(
        sa.select(Franchise.franchID, Franchise.franchName).order_by(
            Franchise.franchName, Franchise.franchID
        )
    )
    form.franchise.choices = [(franchise_id, name) for franchise_id, name in franchises]

    selected_name = None
    player_report = None
    if form.validate_on_submit():
        selected_name = dict(form.franchise.choices)[form.franchise.data]

        statement = (
            sa.select(
                Person.nameFirst.label("first_name"),
                Person.nameLast.label("last_name"),
                sa.func.count(sa.distinct(Appearance.yearID)).label(
                    "franchise_seasons"
                ),
                sa.func.sum(Appearance.G_all).label("franchise_games"),
            )
            .select_from(Appearance)
            .join(
                Team,
                (Team.teamID == Appearance.teamID) & (Team.yearID == Appearance.yearID),
            )
            .join(Person, Person.playerID == Appearance.playerID)
            .where(Team.franchID == form.franchise.data, Appearance.G_all > 0)
            .group_by(Person.playerID, Person.nameFirst, Person.nameLast)
            .order_by(sa.func.rand())
            .limit(1)
        )
        player_report = db.session.execute(statement).mappings().first()

    return render_template(
        "index.html",
        title="Home Page",
        form=form,
        selected_name=selected_name,
        player_report=player_report,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(
            sa.select(User).where(User.username == form.username.data)
        )
        if user is None or not user.check_password(form.password.data):
            flash("Invalid username or password")
            return redirect(url_for("login"))
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get("next")
        if not next_page or urlsplit(next_page).netloc != "":
            next_page = url_for("index")
        return redirect(next_page)
    return render_template("login.html", title="Sign In", form=form)


@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.get("/db-check")
def db_check():
    with db.engine.connect() as conn:
        results = conn.execute(text("SELECT 1")).scalar_one()
        return {"database connected": results == 1}
