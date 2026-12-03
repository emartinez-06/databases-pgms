import os
from dotenv import load_dotenv
from sqlalchemy import URL
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

load_dotenv()

from csi3335f2025 import mysql

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

url = URL.create(
    "mysql+pymysql",
    username=mysql["user"],
    password=mysql["password"],
    host=mysql["host"],
    database=mysql["database"],
)

app.config["SQLALCHEMY_DATABASE_URI"] = url
db = SQLAlchemy(app)
login = LoginManager(app)
login.login_view = "login"

from . import routes
