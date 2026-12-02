import os
from dotenv import load_dotenv
from sqlalchemy import URL
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flash_login import LoginManager
from app.models import User
from app import db

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

url = URL.create(
    "mysql+pymysql",
    username="baseball_user",
    password=os.getenv("PASSWORD"),
    host="127.0.0.1",
    database="baseball",
)

app.config["SQLALCHEMY_DATABASE_URI"] = url
db = SQLAlchemy(app)
login = LoginManager(app)

from . import routes
