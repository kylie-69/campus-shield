import os

import pytest
from werkzeug.security import generate_password_hash


@pytest.fixture()
def app(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "campusshield-test-secret-key-only")
    monkeypatch.setenv("MYSQL_HOST", os.environ.get("MYSQL_TEST_HOST", "127.0.0.1"))
    monkeypatch.setenv("MYSQL_PORT", os.environ.get("MYSQL_TEST_PORT", "3306"))
    monkeypatch.setenv("MYSQL_DATABASE", os.environ.get("MYSQL_TEST_DATABASE", "campus_shield_test"))
    monkeypatch.setenv("MYSQL_USER", os.environ.get("MYSQL_TEST_USER", "root"))
    monkeypatch.setenv("MYSQL_PASSWORD", os.environ.get("MYSQL_TEST_PASSWORD", "root"))
    monkeypatch.setenv("ADMIN_USERNAME", "test-campus-admin")
    monkeypatch.setenv(
        "ADMIN_PASSWORD_HASH",
        generate_password_hash("Test-Admin-Password-Only"),
    )

    from app import create_app
    from app.database import execute_write

    application = create_app()
    application.config.update(TESTING=True)

    with application.app_context():
        execute_write("DELETE FROM reports")

    yield application

    with application.app_context():
        execute_write("DELETE FROM reports")


@pytest.fixture()
def client(app):
    return app.test_client()
