import os

from flask import Flask

from app.database import init_db


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-before-deploy")
    app.config["DATABASE"] = os.path.join(app.instance_path, "campus_shield.sqlite3")
    os.makedirs(app.instance_path, exist_ok=True)

    from app.routes.main import main
    from app.routes.reports import reports
    app.register_blueprint(main)
    app.register_blueprint(reports)

    with app.app_context():
        init_db()

    return app
