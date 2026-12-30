import mysql.connector
from flask import current_app


def get_db_connection():
    return mysql.connector.connect(
        host=current_app.config["MYSQL_HOST"],
        port=current_app.config["MYSQL_PORT"],
        user=current_app.config["MYSQL_USER"],
        password=current_app.config["MYSQL_PASSWORD"],
        database=current_app.config["MYSQL_DATABASE"],
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
        connection_timeout=10,
        autocommit=False,
    )


def fetch_all(sql, params=()):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(sql, tuple(params))
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


def fetch_one(sql, params=()):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(sql, tuple(params))
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


def execute_write(sql, params=()):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(sql, tuple(params))
        connection.commit()
        return cursor.rowcount
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def init_db():
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id VARCHAR(40) PRIMARY KEY,
                reporter_name VARCHAR(80) NULL,
                category VARCHAR(40) NOT NULL,
                sender VARCHAR(160) NULL,
                suspicious_url VARCHAR(2048) NULL,
                message_content TEXT NOT NULL,
                extra_details TEXT NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'Pending',
                severity VARCHAR(10) NOT NULL DEFAULT 'Medium',
                published_at DATETIME(6) NULL,
                tracking_token_hash CHAR(64) NULL,
                created_at DATETIME(6) NOT NULL,
                INDEX idx_reports_status_published (status, published_at),
                INDEX idx_reports_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )

        cursor.execute("SHOW COLUMNS FROM reports")
        existing_columns = {row[0] for row in cursor.fetchall()}

        if "severity" not in existing_columns:
            cursor.execute(
                "ALTER TABLE reports ADD COLUMN severity VARCHAR(10) NOT NULL DEFAULT 'Medium'"
            )

        if "published_at" not in existing_columns:
            cursor.execute(
                "ALTER TABLE reports ADD COLUMN published_at DATETIME(6) NULL"
            )

        if "tracking_token_hash" not in existing_columns:
            cursor.execute(
                "ALTER TABLE reports ADD COLUMN tracking_token_hash CHAR(64) NULL"
            )

        cursor.execute(
            """
            UPDATE reports
            SET published_at = created_at
            WHERE status = 'Fraudulent' AND published_at IS NULL
            """
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()
