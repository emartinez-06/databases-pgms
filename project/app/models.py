from werkzeug.security import generate_password_hash, check_password_hash
import sqlalchemy as sa
import sqlalchemy.orm as so
from . import db, login
from flask_login import UserMixin


@login.user_loader
def load_user(id):
    return db.session.get(User, int(id))


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    username: so.Mapped[str] = so.mapped_column(sa.String(64), unique=True)
    password_hash: so.Mapped[str] = so.mapped_column(sa.String(255))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return "<User {}>".format(self.username)


class Franchise(db.Model):
    __tablename__ = "franchises"

    franchID: so.Mapped[str] = so.mapped_column(primary_key=True)
    franchName: so.Mapped[str] = so.mapped_column()


class FranchiseSelection(db.Model):
    __tablename__ = "franchise_selections"

    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    user_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey("users.id"))
    franchise_id: so.Mapped[str] = so.mapped_column(sa.String(3))


class Appearance(db.Model):
    __tablename__ = "appearances"

    appearances_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    teamID: so.Mapped[str] = so.mapped_column("teamId")
    yearID: so.Mapped[int] = so.mapped_column()
    G_all: so.Mapped[int | None] = so.mapped_column()
    G_dh: so.Mapped[int | None] = so.mapped_column()


class Batting(db.Model):
    __tablename__ = "batting"

    batting_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    teamID: so.Mapped[str] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column("yearId")
    b_G: so.Mapped[int | None] = so.mapped_column()


class Pitching(db.Model):
    __tablename__ = "pitching"

    pitching_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    teamID: so.Mapped[str] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column()
    p_G: so.Mapped[int | None] = so.mapped_column()


class Fielding(db.Model):
    __tablename__ = "fielding"

    fielding_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    teamID: so.Mapped[str] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column()
    position: so.Mapped[str] = so.mapped_column()
    f_G: so.Mapped[int | None] = so.mapped_column()


class Team(db.Model):
    __tablename__ = "teams"

    teams_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    teamID: so.Mapped[str] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column()
    franchID: so.Mapped[str] = so.mapped_column()


class Person(db.Model):
    __tablename__ = "people"

    playerID: so.Mapped[str] = so.mapped_column(primary_key=True)
    nameFirst: so.Mapped[str | None] = so.mapped_column()
    nameLast: so.Mapped[str | None] = so.mapped_column()


class Manager(db.Model):
    __tablename__ = "managers"

    managers_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    teamID: so.Mapped[str] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column()
    manager_G: so.Mapped[int | None] = so.mapped_column()


class PostseasonSeries(db.Model):
    __tablename__ = "seriespost"

    seriespost_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    teamIDwinner: so.Mapped[str] = so.mapped_column()
    teamIDloser: so.Mapped[str] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column()
    round: so.Mapped[str] = so.mapped_column()


class Award(db.Model):
    __tablename__ = "awards"

    awards_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column()
    awardID: so.Mapped[str] = so.mapped_column()


class AllStarAppearance(db.Model):
    __tablename__ = "allstarfull"

    allstarfull_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    teamID: so.Mapped[str | None] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column()
    GP: so.Mapped[int | None] = so.mapped_column()


class HallOfFameBallot(db.Model):
    __tablename__ = "halloffame"

    halloffame_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    yearID: so.Mapped[int] = so.mapped_column()
    votedBy: so.Mapped[str | None] = so.mapped_column()
    votes: so.Mapped[int | None] = so.mapped_column()
    ballots: so.Mapped[int | None] = so.mapped_column()
    inducted: so.Mapped[str | None] = so.mapped_column()
