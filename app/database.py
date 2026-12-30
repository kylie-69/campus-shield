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
                severity TEXT NOT NULL DEFAULT 'Medium',
                published_at TEXT,
                tracking_token_hash TEXT,
                created_at TEXT NOT NULL
            )
            """
        )

        existing_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(reports)").fetchall()
        }

        if "severity" not in existing_columns:
            connection.execute(
                "ALTER TABLE reports ADD COLUMN severity TEXT NOT NULL DEFAULT 'Medium'"
            )

        if "published_at" not in existing_columns:
            connection.execute(
                "ALTER TABLE reports ADD COLUMN published_at TEXT"
            )

        if "tracking_token_hash" not in existing_columns:
            connection.execute(
                "ALTER TABLE reports ADD COLUMN tracking_token_hash TEXT"
            )

        # Reports already marked Fraudulent by an administrator are verified alerts.
        connection.execute(
            """
            UPDATE reports
            SET published_at = created_at
            WHERE status = 'Fraudulent' AND published_at IS NULL
            """
        )
        connection.commit()
    finally:
        connection.close()
