import hmac
import secrets
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import (
    Blueprint,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.database import get_db_connection

reports = Blueprint("reports", __name__)

CATEGORIES = (
    "Scholarship",
    "Exam result",
    "Fee payment",
    "Internship",
    "Other",
)


def make_csrf_token():
    token = secrets.token_urlsafe(32)
    session["csrf_token"] = token
    return token


@reports.route("/report", methods=["GET", "POST"])
def submit_report():
    if request.method == "GET":
        return render_template(
            "report.html",
            categories=CATEGORIES,
            form_data={},
            errors=[],
            csrf_token=make_csrf_token(),
        )

    submitted_token = request.form.get("csrf_token", "")
    saved_token = session.get("csrf_token", "")
    if not saved_token or not hmac.compare_digest(submitted_token, saved_token):
        abort(400, description="Your form session expired. Please reload and try again.")

    form_data = {
        "reporter_name": request.form.get("reporter_name", "").strip(),
        "category": request.form.get("category", "").strip(),
        "sender": request.form.get("sender", "").strip(),
        "suspicious_url": request.form.get("suspicious_url", "").strip(),
        "message_content": request.form.get("message_content", "").strip(),
        "extra_details": request.form.get("extra_details", "").strip(),
    }

    errors = []
    limits = {
        "reporter_name": 80,
        "sender": 160,
        "suspicious_url": 2048,
        "message_content": 5000,
        "extra_details": 2000,
    }

    for field, limit in limits.items():
        if len(form_data[field]) > limit:
            errors.append(f"{field.replace('_', ' ').capitalize()} must be {limit} characters or fewer.")

    if form_data["category"] not in CATEGORIES:
        errors.append("Please choose a valid report category.")

    if not form_data["message_content"]:
        errors.append("Please include the suspicious message or a description of it.")

    suspicious_url = form_data["suspicious_url"]
    if suspicious_url:
        parsed_url = urlparse(suspicious_url)
        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            errors.append("Enter a complete link beginning with http:// or https://.")

    if errors:
        return render_template(
            "report.html",
            categories=CATEGORIES,
            form_data=form_data,
            errors=errors,
            csrf_token=make_csrf_token(),
        ), 400

    now = datetime.now(timezone.utc)
    report_id = f"CS-{now.strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"
    created_at = now.isoformat(timespec="seconds")

    connection = get_db_connection()
    try:
        connection.execute(
            """
            INSERT INTO reports (
                id, reporter_name, category, sender, suspicious_url,
                message_content, extra_details, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                report_id,
                form_data["reporter_name"] or None,
                form_data["category"],
                form_data["sender"] or None,
                suspicious_url or None,
                form_data["message_content"],
                form_data["extra_details"] or None,
                created_at,
            ),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        current_app.logger.exception("Could not save a CampusShield report.")
        abort(500, description="We could not save your report. Please try again.")
    finally:
        connection.close()

    session.pop("csrf_token", None)
    return redirect(url_for("reports.report_submitted", report_id=report_id))


@reports.get("/report/submitted/<report_id>")
def report_submitted(report_id):
    return render_template("report_success.html", report_id=report_id)
