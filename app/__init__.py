import os

from dotenv import load_dotenv
from flask import Flask

load_dotenv()

from app.database import init_db


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-change-before-deploy"),
        ADMIN_USERNAME=os.environ.get("ADMIN_USERNAME"),
        ADMIN_PASSWORD_HASH=os.environ.get("ADMIN_PASSWORD_HASH"),
        MYSQL_HOST=os.environ.get("MYSQL_HOST") or os.environ.get("MYSQLHOST") or "localhost",
        MYSQL_PORT=int(os.environ.get("MYSQL_PORT") or os.environ.get("MYSQLPORT") or "3306"),
        MYSQL_DATABASE=os.environ.get("MYSQL_DATABASE") or os.environ.get("MYSQLDATABASE") or "campus_shield",
        MYSQL_USER=os.environ.get("MYSQL_USER") or os.environ.get("MYSQLUSER") or "campus_user",
        MYSQL_PASSWORD=os.environ.get("MYSQL_PASSWORD") or os.environ.get("MYSQLPASSWORD") or "",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
    )

    from app.routes.main import main
    from app.routes.reports import reports
    from app.routes.admin import admin

    app.register_blueprint(main)
    app.register_blueprint(reports)
    app.register_blueprint(admin)

    with app.app_context():
        init_db()

    return app
