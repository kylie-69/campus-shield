import hmac
import secrets
from datetime import datetime, timezone
from functools import wraps

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from app.database import get_db_connection

admin = Blueprint("admin", __name__, url_prefix="/admin")
ALLOWED_STATUSES = {"Pending", "Genuine", "Fraudulent"}
ALLOWED_SEVERITIES = {"Low", "Medium", "High"}


def create_csrf_token():
    token = secrets.token_urlsafe(32)
    session["admin_csrf_token"] = token
    return token


def validate_csrf_token():
    submitted = request.form.get("csrf_token", "")
    saved = session.get("admin_csrf_token", "")
    if not saved or not hmac.compare_digest(submitted, saved):
        abort(400, description="Your admin session expired. Reload the page and try again.")


def admin_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin.login"))
        return view(**kwargs)
    return wrapped_view


def admin_credentials_configured():
    return bool(
        current_app.config.get("ADMIN_USERNAME")
        and current_app.config.get("ADMIN_PASSWORD_HASH")
    )


@admin.route("/login", methods=["GET", "POST"])
def login():
    if not admin_credentials_configured():
        abort(503, description="Admin access has not been configured on this server.")

    if session.get("is_admin"):
        return redirect(url_for("admin.dashboard"))

    error = None
    if request.method == "POST":
        validate_csrf_token()
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        expected_username = current_app.config["ADMIN_USERNAME"]
        password_hash = current_app.config["ADMIN_PASSWORD_HASH"]

        username_ok = hmac.compare_digest(username, expected_username)
        password_ok = check_password_hash(password_hash, password)

        if username_ok and password_ok:
            session.clear()
            session["is_admin"] = True
            return redirect(url_for("admin.dashboard"))

        error = "The username or password is incorrect."

    return render_template(
        "admin_login.html",
        csrf_token=create_csrf_token(),
        error=error,
    )


@admin.post("/logout")
@admin_required
def logout():
    validate_csrf_token()
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("admin.login"))


@admin.get("/")
@admin_required
def dashboard():
    connection = get_db_connection()
    try:
        report_rows = connection.execute(
            "SELECT * FROM reports ORDER BY created_at DESC"
        ).fetchall()
        counts = connection.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
                SUM(CASE WHEN status = 'Genuine' THEN 1 ELSE 0 END) AS genuine,
                SUM(CASE WHEN status = 'Fraudulent' THEN 1 ELSE 0 END) AS fraudulent
            FROM reports
            """
        ).fetchone()
    finally:
        connection.close()

    return render_template(
        "admin_dashboard.html",
        reports=report_rows,
        counts=counts,
        csrf_token=create_csrf_token(),
        statuses=sorted(ALLOWED_STATUSES),
        severity_levels=sorted(ALLOWED_SEVERITIES),
    )


@admin.post("/reports/<report_id>/status")
@admin_required
def update_report_status(report_id):
    validate_csrf_token()
    new_status = request.form.get("status", "")
    new_severity = request.form.get("severity", "Medium")

    if new_status not in ALLOWED_STATUSES:
        abort(400, description="Invalid report status.")

    if new_severity not in ALLOWED_SEVERITIES:
        abort(400, description="Invalid alert severity.")

    published_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    connection = get_db_connection()
    try:
        result = connection.execute(
            """
            UPDATE reports
            SET status = ?,
                severity = ?,
                published_at = CASE
                    WHEN ? = 'Fraudulent' THEN COALESCE(published_at, ?)
                    ELSE NULL
                END
            WHERE id = ?
            """,
            (new_status, new_severity, new_status, published_at, report_id),
        )
        connection.commit()
        if result.rowcount == 0:
            abort(404, description="Report not found.")
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    if new_status == "Fraudulent":
        flash(f"Report {report_id} verified and published as a {new_severity.lower()} severity alert.", "success")
    else:
        flash(f"Report {report_id} updated to {new_status} and removed from public alerts.", "success")

    return redirect(url_for("admin.dashboard"))
