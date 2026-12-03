from . import app, db
from flask import abort, render_template, flash, redirect, url_for, request
import sqlalchemy as sa
from sqlalchemy import text
from .forms import FranchiseForm, LoginForm, RegistrationForm
from flask_login import current_user, login_user, login_required, logout_user
from .models import Franchise, FranchiseSelection, User
from .reports import (
    build_manager_report,
    build_player_report,
    draw_franchise_member,
    list_franchise_all_stars,
    list_franchise_managers_without_playing_careers,
    list_random_franchise_players,
)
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

    if request.method in ("GET", "HEAD"):
        # The most recent saved selection supplies the dropdown default.
        recent_franchises = db.session.execute(
            sa.select(Franchise.franchID, Franchise.franchName)
            .join(
                FranchiseSelection,
                FranchiseSelection.franchise_id == Franchise.franchID,
            )
            .where(FranchiseSelection.user_id == current_user.id)
            .order_by(FranchiseSelection.id.desc())
            .limit(5)
        ).all()
        if recent_franchises:
            form.franchise.data = recent_franchises[0].franchID

        return render_template(
            "index.html",
            title="Home Page",
            form=form,
            show_history=request.args.get("show") == "history",
            recent_franchises=recent_franchises,
        )

    if form.validate_on_submit():
        franchise_id = form.franchise.data
        selection = FranchiseSelection(
            user_id=current_user.id,
            franchise_id=franchise_id,
        )
        db.session.add(selection)
        db.session.commit()

        action = request.form.get("action")
        if action == "cheat":
            return render_template(
                "index.html",
                title="Home Page",
                form=form,
                cheat_franchise_name=dict(form.franchise.choices)[franchise_id],
                cheat_franchise_id=franchise_id,
                cheat_players=list_franchise_all_stars(franchise_id),
            )
        if action == "list":
            return render_template(
                "index.html",
                title="Home Page",
                form=form,
                list_franchise_name=dict(form.franchise.choices)[franchise_id],
                list_franchise_id=franchise_id,
                list_players=list_random_franchise_players(franchise_id),
            )
        if action == "managers":
            return render_template(
                "index.html",
                title="Home Page",
                form=form,
                managers_franchise_name=dict(form.franchise.choices)[franchise_id],
                managers_franchise_id=franchise_id,
                managers=list_franchise_managers_without_playing_careers(franchise_id),
            )
        if action == "history_select":
            players = list_random_franchise_players(franchise_id, limit=1)
            if not players:
                flash("No players were found for that franchise.")
                return render_template("index.html", title="Home Page", form=form)
            candidate = players[0].playerID, "Player"
        else:
            candidate = draw_franchise_member(franchise_id)

        if candidate is None:
            flash("No players or managers were found for that franchise.")
            return render_template("index.html", title="Home Page", form=form)

        person_id, role = candidate
        builder = build_player_report if role == "Player" else build_manager_report
        return render_template(
            "index.html",
            title="Home Page",
            form=form,
            franchise_name=dict(form.franchise.choices)[franchise_id],
            report_type=role,
            report=builder(person_id, franchise_id),
        )

    return render_template("index.html", title="Home Page", form=form)


@app.get("/franchises/<franchise_id>/players/<player_id>")
@login_required
def player_report(franchise_id, player_id):
    franchise = db.session.get(Franchise, franchise_id)
    if franchise is None:
        abort(404)

    report = build_player_report(player_id, franchise_id)
    if report is None:
        abort(404)

    return render_template(
        "member_report.html",
        title="Player Report",
        franchise_name=franchise.franchName,
        report_type="Player",
        report=report,
    )


@app.get("/franchises/<franchise_id>/managers/<manager_id>")
@login_required
def manager_report(franchise_id, manager_id):
    franchise = db.session.get(Franchise, franchise_id)
    if franchise is None:
        abort(404)

    report = build_manager_report(manager_id, franchise_id)
    if report is None:
        abort(404)

    return render_template(
        "member_report.html",
        title="Manager Report",
        franchise_name=franchise.franchName,
        report_type="Manager",
        report=report,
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
