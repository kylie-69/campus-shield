import hashlib
import re

from app.database import fetch_all, fetch_one


def csrf_from(response):
    html = response.get_data(as_text=True)
    match = re.search(r'name="csrf_token" value="([^"]+)"', html)
    assert match, "Expected a CSRF token in the rendered form"
    return match.group(1)


def submit_sample_report(client):
    form_page = client.get("/report")
    assert form_page.status_code == 200

    response = client.post(
        "/report",
        data={
            "csrf_token": csrf_from(form_page),
            "reporter_name": "Test Student",
            "category": "Scholarship",
            "sender": "Campus Scholarship Office",
            "suspicious_url": "https://example.invalid/scholarship",
            "message_content": "TEST ONLY: claim your scholarship by sharing your password.",
            "extra_details": "Received in a test email.",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    report_id_match = re.search(r"CS-\d{8}-[A-F0-9]{16}", html)
    tracking_match = re.search(
        r'<strong id="tracking-code-value">([^<]+)</strong>',
        html,
    )
    assert report_id_match, "The confirmation should display the report ID"
    assert tracking_match, "The confirmation should display the private tracking code once"
    return report_id_match.group(0), tracking_match.group(1)


def login_as_admin(client):
    page = client.get("/admin/login")
    assert page.status_code == 200

    response = client.post(
        "/admin/login",
        data={
            "csrf_token": csrf_from(page),
            "username": "test-campus-admin",
            "password": "Test-Admin-Password-Only",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Report review dashboard" in response.data


def test_public_pages_render(client):
    for path in ("/", "/report", "/track", "/alerts"):
        response = client.get(path)
        assert response.status_code == 200


def test_health_check_reports_database_connection(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy", "database": "connected"}


def test_student_report_is_saved_and_tracking_is_private(app, client):
    report_id, tracking_code = submit_sample_report(client)

    with app.app_context():
        record = fetch_one(
            "SELECT * FROM reports WHERE id = %s",
            (report_id,),
        )

    assert record is not None
    assert record["category"] == "Scholarship"
    assert record["status"] == "Pending"
    assert record["tracking_token_hash"] == hashlib.sha256(
        tracking_code.encode("utf-8")
    ).hexdigest()
    assert record["tracking_token_hash"] != tracking_code

    tracking_page = client.get("/track")
    invalid = client.post(
        "/track",
        data={
            "csrf_token": csrf_from(tracking_page),
            "report_id": report_id,
            "tracking_code": "incorrect-tracking-code",
        },
    )
    assert invalid.status_code == 400
    assert b"We could not find a matching report" in invalid.data

    tracking_page = client.get("/track")
    valid = client.post(
        "/track",
        data={
            "csrf_token": csrf_from(tracking_page),
            "report_id": report_id,
            "tracking_code": tracking_code,
        },
    )
    assert valid.status_code == 200
    assert report_id.encode() in valid.data
    assert b"Pending" in valid.data
    assert b"TEST ONLY: claim your scholarship" not in valid.data
    assert b"Test Student" not in valid.data


def test_admin_can_publish_and_unpublish_verified_alert(app, client):
    report_id, _ = submit_sample_report(client)
    admin_client = app.test_client()
    login_as_admin(admin_client)

    dashboard = admin_client.get("/admin/")
    assert dashboard.status_code == 200
    # Reported phishing URLs must never become clickable links in the admin UI.
    assert b"https://example.invalid/scholarship" in dashboard.data
    assert b'href="https://example.invalid/scholarship"' not in dashboard.data
    assert b"Untrusted URL" in dashboard.data

    published = admin_client.post(
        f"/admin/reports/{report_id}/status",
        data={
            "csrf_token": csrf_from(dashboard),
            "status": "Fraudulent",
            "severity": "High",
        },
        follow_redirects=True,
    )
    assert published.status_code == 200
    assert b"Fraudulent" in published.data

    public_alerts = client.get("/alerts")
    assert public_alerts.status_code == 200
    assert b"TEST ONLY: claim your scholarship" in public_alerts.data
    assert b"High severity" in public_alerts.data
    assert b"example.invalid" in public_alerts.data

    dashboard = admin_client.get("/admin/")
    genuine = admin_client.post(
        f"/admin/reports/{report_id}/status",
        data={
            "csrf_token": csrf_from(dashboard),
            "status": "Genuine",
            "severity": "Low",
        },
        follow_redirects=True,
    )
    assert genuine.status_code == 200

    public_alerts = client.get("/alerts")
    assert public_alerts.status_code == 200
    assert b"TEST ONLY: claim your scholarship" not in public_alerts.data



def test_mysql_schema_contains_required_application_columns(app):
    with app.app_context():
        columns = fetch_all("SHOW COLUMNS FROM reports")

    names = {column["Field"] for column in columns}
    assert {
        "id",
        "category",
        "message_content",
        "status",
        "severity",
        "published_at",
        "tracking_token_hash",
        "created_at",
    }.issubset(names)


def test_admin_dashboard_requires_authentication(client):
    response = client.get("/admin/", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/admin/login")
