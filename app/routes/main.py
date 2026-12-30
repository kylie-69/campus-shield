from flask import Blueprint, render_template, request

from app.database import get_db_connection

main = Blueprint("main", __name__)
SEVERITY_LEVELS = {"Low", "Medium", "High"}


@main.get("/")
def index():
    return render_template("index.html")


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
        conditions.append("severity = ?")
        parameters.append(selected_severity)

    if search_query:
        like_query = f"%{search_query}%"
        conditions.append(
            """
            (
                category LIKE ? OR
                sender LIKE ? OR
                suspicious_url LIKE ? OR
                message_content LIKE ? OR
                extra_details LIKE ?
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

    connection = get_db_connection()
    try:
        alert_rows = connection.execute(sql, parameters).fetchall()
    finally:
        connection.close()

    return render_template(
        "alerts.html",
        alerts=alert_rows,
        search_query=search_query,
        selected_severity=selected_severity,
        severity_levels=sorted(SEVERITY_LEVELS),
    )
