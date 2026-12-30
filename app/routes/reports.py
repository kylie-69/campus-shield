import hashlib
import hmac
import secrets
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import (
    Blueprint,
    abort,
    current_app,
    make_response,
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


def make_tracking_csrf_token():
    token = secrets.token_urlsafe(32)
    session["track_csrf_token"] = token
    return token


def private_page(template, **context):
    response = make_response(render_template(template, **context))
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return response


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
    report_id = f"CS-{now.strftime('%Y%m%d')}-{secrets.token_hex(8).upper()}"
    tracking_code = secrets.token_urlsafe(32)
    tracking_code_hash = hashlib.sha256(tracking_code.encode("utf-8")).hexdigest()
    created_at = now.isoformat(timespec="seconds")

    connection = get_db_connection()
    try:
        connection.execute(
            """
            INSERT INTO reports (
                id, reporter_name, category, sender, suspicious_url,
                message_content, extra_details, tracking_token_hash, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                report_id,
                form_data["reporter_name"] or None,
                form_data["category"],
                form_data["sender"] or None,
                suspicious_url or None,
                form_data["message_content"],
                form_data["extra_details"] or None,
                tracking_code_hash,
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
    # Show the private code once on the confirmation page; only its hash is stored in SQLite.
    session["new_report_id"] = report_id
    session["new_report_tracking_code"] = tracking_code
    return redirect(url_for("reports.report_submitted", report_id=report_id))


@reports.get("/report/submitted/<report_id>")
def report_submitted(report_id):
    tracking_code = None
    if session.get("new_report_id") == report_id:
        tracking_code = session.pop("new_report_tracking_code", None)
        session.pop("new_report_id", None)

    return private_page(
        "report_success.html",
        report_id=report_id,
        tracking_code=tracking_code,
    )


@reports.route("/track", methods=["GET", "POST"])
def track_report():
    if request.method == "GET":
        return private_page(
            "report_tracking.html",
            csrf_token=make_tracking_csrf_token(),
            result=None,
            error=None,
            report_id="",
        )

    submitted_token = request.form.get("csrf_token", "")
    saved_token = session.get("track_csrf_token", "")
    if not saved_token or not hmac.compare_digest(submitted_token, saved_token):
        abort(400, description="Your tracking form expired. Please reload and try again.")

    session.pop("track_csrf_token", None)
    report_id = request.form.get("report_id", "").strip().upper()
    tracking_code = request.form.get("tracking_code", "").strip()

    if not report_id or len(report_id) > 40 or not tracking_code or len(tracking_code) > 128:
        return private_page(
            "report_tracking.html",
            csrf_token=make_tracking_csrf_token(),
            result=None,
            error="We could not find a matching report. Check both values and try again.",
            report_id=report_id,
        ), 400

    supplied_hash = hashlib.sha256(tracking_code.encode("utf-8")).hexdigest()
    connection = get_db_connection()
    try:
        row = connection.execute(
            """
            SELECT id, category, status, created_at, tracking_token_hash
            FROM reports
            WHERE id = ?
            """,
            (report_id,),
        ).fetchone()
    finally:
        connection.close()

    valid_code = bool(
        row
        and row["tracking_token_hash"]
        and hmac.compare_digest(supplied_hash, row["tracking_token_hash"])
    )

    if not valid_code:
        return private_page(
            "report_tracking.html",
            csrf_token=make_tracking_csrf_token(),
            result=None,
            error="We could not find a matching report. Check both values and try again.",
            report_id=report_id,
        ), 400

    safe_result = {
        "id": row["id"],
        "category": row["category"],
        "status": row["status"],
        "created_at": row["created_at"],
    }
    return private_page(
        "report_tracking.html",
        csrf_token=make_tracking_csrf_token(),
        result=safe_result,
        error=None,
        report_id=report_id,
    )
