import os
import sqlite3

from flask import current_app


def get_db_connection():
    connection = sqlite3.connect(current_app.config["DATABASE"])
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    database_path = current_app.config["DATABASE"]
    os.makedirs(os.path.dirname(database_path), exist_ok=True)

    connection = get_db_connection()
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY,
                reporter_name TEXT,
                category TEXT NOT NULL,
                sender TEXT,
                suspicious_url TEXT,
                message_content TEXT NOT NULL,
                extra_details TEXT,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        connection.close()
