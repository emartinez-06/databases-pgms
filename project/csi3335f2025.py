import os

# For local development, Flask loads PASSWORD from .env before importing this file.
mysql = {
    "host": "127.0.0.1",
    "user": "baseball_user",
    "password": os.getenv("PASSWORD"),
    "database": "baseball",
}
