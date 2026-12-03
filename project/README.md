# Baseball franchise reports

1. Install the pinned packages in `requirements.txt` with Python 3.13.9.
2. Run `martinez.sql` against the class `baseball` database.
3. Set the connection values in `csi3335f2025.py`. The supplied local configuration reads the database password from `PASSWORD` in the environment or a local `.env` file.
4. Set `SECRET_KEY` in the environment or local `.env` file. Generate a value with `python -c "import secrets; print(secrets.token_hex(32))"`.
5. Run `python -m flask run` and open `http://127.0.0.1:5001`.

On a fresh setup, sign in as `project_demo` with password `BaseballDemo2026!`, or register a new user.
