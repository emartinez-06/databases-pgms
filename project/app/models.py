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


class Appearance(db.Model):
    __tablename__ = "appearances"

    appearances_ID: so.Mapped[int] = so.mapped_column(primary_key=True)
    playerID: so.Mapped[str] = so.mapped_column()
    teamID: so.Mapped[str] = so.mapped_column("teamId")
    yearID: so.Mapped[int] = so.mapped_column()
    G_all: so.Mapped[int | None] = so.mapped_column()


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
