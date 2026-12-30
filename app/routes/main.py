from flask import Blueprint, abort, current_app, jsonify, render_template, request

from app.database import fetch_all, fetch_one

main = Blueprint("main", __name__)
SEVERITY_LEVELS = {"Low", "Medium", "High"}


@main.get("/")
def index():
    return render_template("index.html")


@main.get("/healthz")
def healthz():
    try:
        fetch_one("SELECT 1 AS healthy")
    except Exception:
        current_app.logger.exception("CampusShield health check failed.")
        return jsonify({"status": "unhealthy", "database": "unavailable"}), 503

    return jsonify({"status": "healthy", "database": "connected"}), 200


@main.get("/alerts")
def alerts():
    search_query = request.args.get("q", "").strip()[:100]
    selected_severity = request.args.get("severity", "").strip().title()

    if selected_severity not in SEVERITY_LEVELS:
        selected_severity = ""

    conditions = [
        "status = 'Fraudulent'",
        "published_at IS NOT NULL",
    ]
    parameters = []

    if selected_severity:
        conditions.append("severity = %s")
        parameters.append(selected_severity)

    if search_query:
        like_query = f"%{search_query}%"
        conditions.append(
            """
            (
                category LIKE %s OR
                sender LIKE %s OR
                suspicious_url LIKE %s OR
                message_content LIKE %s OR
                extra_details LIKE %s
            )
            """
        )
        parameters.extend([like_query] * 5)

    sql = f"""
        SELECT id, category, sender, suspicious_url, message_content,
               extra_details, severity, published_at
        FROM reports
        WHERE {" AND ".join(conditions)}
        ORDER BY published_at DESC
        LIMIT 100
    """

    try:
        alert_rows = fetch_all(sql, parameters)
    except Exception:
        current_app.logger.exception("Could not load public phishing alerts.")
        abort(500, description="Verified alerts are temporarily unavailable.")

    return render_template(
        "alerts.html",
        alerts=alert_rows,
        search_query=search_query,
        selected_severity=selected_severity,
        severity_levels=sorted(SEVERITY_LEVELS),
    )
