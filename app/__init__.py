import os

from flask import Flask

from app.database import init_db


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-change-before-deploy"),
        DATABASE=os.path.join(app.instance_path, "campus_shield.sqlite3"),
        ADMIN_USERNAME=os.environ.get("ADMIN_USERNAME"),
        ADMIN_PASSWORD_HASH=os.environ.get("ADMIN_PASSWORD_HASH"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
    )

    os.makedirs(app.instance_path, exist_ok=True)

    from app.routes.main import main
    from app.routes.reports import reports
    from app.routes.admin import admin

    app.register_blueprint(main)
    app.register_blueprint(reports)
    app.register_blueprint(admin)

    with app.app_context():
        init_db()

    return app
