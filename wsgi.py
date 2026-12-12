"""WSGI entry point for hosting StudyBuddy."""

from flask_auu import create_app

application = create_app()
if not application.secret_key or application.secret_key == "dev":
    raise RuntimeError("Set FLASK_SECRET_KEY before starting the WSGI server.")
