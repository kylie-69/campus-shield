# CampusShield 🛡️
### Campus Phishing Reporter

CampusShield is a campus-focused phishing reporting portal. Students can submit suspicious scholarship, exam, fee-payment, and internship messages. Administrators review submissions, and confirmed fraudulent reports are published as public safety alerts.

## Required Technology Stack

| Layer | Technology |
|---|---|
| Frontend structure | HTML5 |
| Styling | CSS3 |
| Frontend interactions | JavaScript |
| Backend | Python 3 + Flask |
| Database | MySQL 8+ |

MySQL is the application's primary database. SQLite is not used by the running application.

## Features

### Student portal
- Submit suspicious messages with category, sender, URL, and context.
- Server-side validation plus JavaScript validation and live character counters.
- Receive a report reference ID and a one-time private tracking code.
- Copy the private tracking code from the confirmation page.
- Track a report using both the report ID and private code.
- View only the report category, submission date, and review status in the tracking result.

### Admin portal
- Environment-configured administrator login.
- View submitted reports and status totals.
- Mark reports as Pending, Genuine, or Fraudulent.
- Choose Low, Medium, or High severity.
- Confirm before publishing a report as fraudulent.
- Reports marked Fraudulent appear in the public alerts feed. Changing a report to Pending or Genuine removes it from that feed.

### Public alerts
- View administrator-verified phishing alerts.
- Search by sender, category, URL, or message.
- Filter alerts by severity.
- Suspicious URLs are shown as plain text, not clickable links.

## Project Structure

```
campus-shield/
├── .github/workflows/mysql-tests.yml
├── app/
│   ├── routes/
│   │   ├── main.py
│   │   ├── reports.py
│   │   └── admin.py
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/app.js
│   ├── templates/
│   │   ├── index.html
│   │   ├── report.html
│   │   ├── report_success.html
│   │   ├── report_tracking.html
│   │   ├── alerts.html
│   │   ├── admin_login.html
│   │   └── admin_dashboard.html
│   ├── __init__.py
│   └── database.py
├── database/
│   ├── schema.sql
│   └── init-test-db.sql
├── tests/
│   ├── conftest.py
│   └── test_flows.py
├── .env.example
├── .gitignore
├── compose.yaml
├── pytest.ini
├── railway.json
├── Procfile
├── requirements.txt
├── requirements-dev.txt
├── run.py
└── README.md
```

## Local Setup

### 1. Prepare environment variables

Copy `.env.example` to `.env` and replace all example values:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Generate an administrator password hash:

```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_STRONG_ADMIN_PASSWORD'))"
```

Paste the generated hash into `ADMIN_PASSWORD_HASH`. Use unique values for `SECRET_KEY`, `MYSQL_ROOT_PASSWORD`, and `MYSQL_PASSWORD`. Set `MYSQL_TEST_PASSWORD` to the MySQL root password for the local test database.

### 2. Start MySQL 8 with Docker Compose

Install Docker Desktop, then run:

```bash
docker compose up -d db
docker compose ps
```

The Compose service starts MySQL 8, creates the `campus_shield` application database and the separate `campus_shield_test` test database, and stores its data in a named Docker volume.

The test database initialization script runs when the MySQL data volume is first created. If you already have an older volume, create the test database manually:

```bash
docker compose exec db mysql -uroot -p -e "CREATE DATABASE IF NOT EXISTS campus_shield_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

### 3. Install Python packages

Use Python 3.10 or later:

```bash
python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install application and test dependencies:

```bash
pip install -r requirements-dev.txt
```

### 4. Run the application

```bash
python run.py
```

Open these routes:

| Page | URL |
|---|---|
| Student home | http://127.0.0.1:5000/ |
| Submit a report | http://127.0.0.1:5000/report |
| Track a report | http://127.0.0.1:5000/track |
| Verified alerts | http://127.0.0.1:5000/alerts |
| Admin login | http://127.0.0.1:5000/admin/login |
| Admin dashboard | http://127.0.0.1:5000/admin/ |

The Flask application creates or upgrades the `reports` table when it starts. The matching table definition is in `database/schema.sql`.

## Run Automated Tests

Tests use the separate `campus_shield_test` database, not the application database. Confirm that the MySQL service is running and that `MYSQL_TEST_HOST`, `MYSQL_TEST_PORT`, `MYSQL_TEST_DATABASE`, `MYSQL_TEST_USER`, and `MYSQL_TEST_PASSWORD` in `.env` point to the test database.

Run:

```bash
python -m compileall -q app tests
node --check app/static/js/app.js
pytest -v
```

The integration suite covers:
- Student, report, tracking, and alerts pages render.
- A student report is inserted into MySQL.
- The tracking code is stored as a SHA-256 hash.
- Invalid tracking credentials are rejected.
- Valid tracking credentials expose status only, not the submitted message or reporter name.
- Admin dashboard access requires authentication.
- Admin review publishes a fraudulent alert and changing the status to Genuine removes it from the public feed.
- The MySQL reports table contains the fields required by the application.

## Deployment

The repository includes `railway.json` and a `Procfile` for production startup with Gunicorn. The `/healthz` endpoint checks whether MySQL is reachable and is used as the deployment health check.

To deploy on Railway:

1. Connect the Railway account and create a new project from this GitHub repository.
2. Add a MySQL service to the same project.
3. In the Flask app service, set `SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_PASSWORD_HASH`, and `COOKIE_SECURE=1`.
4. Map the MySQL service variables to the app's `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, and `MYSQL_PASSWORD` settings. The app also recognizes Railway's native `MYSQLHOST`, `MYSQLPORT`, `MYSQLDATABASE`, `MYSQLUSER`, and `MYSQLPASSWORD` names.
5. Deploy the app service and confirm its `/healthz` check returns HTTP 200.

Do not commit a real `.env` file or database credentials. The application creates or upgrades the `reports` table when it starts.


The latest verified CI run passed:
- **5 MySQL integration tests passed**
- Python syntax compilation passed
- JavaScript syntax check passed

## Database Notes

- MySQL is the application's live database.
- The schema uses InnoDB and utf8mb4.
- Existing MySQL installations are upgraded for severity, publication timestamp, and tracking-token hash fields.
- Older SQLite data from the first prototype is not imported automatically. Back up and migrate any records that need to be retained before switching environments.
- The test database must be kept separate from real or production data.

## Security Notes

- The administrator password is stored as a Werkzeug password hash in environment configuration, not as plaintext in the repository.
- Student tracking codes are randomly generated. Only the SHA-256 hash is stored in MySQL.
- Both the report ID and private tracking code are required to view a report status.
- Tracking results do not expose the submitted message, sender, URL, reporter name, or private notes.
- Report confirmation and tracking responses use no-cache headers.
- Student forms and admin actions use CSRF tokens.
- Before public deployment, add rate limiting to report submissions, tracking lookups, and admin login; use HTTPS; set strong secrets; and configure MySQL backups and least-privilege credentials.

## Testing Status

The automated integration suite has passed against a GitHub Actions MySQL 8 service. This validates the tested report submission, tracking privacy, admin authentication, alert publication, and schema flows in CI. A production deployment still requires connecting a MySQL service, configuring production secrets, and confirming the live health check.

---
**CampusShield — Detect. Report. Protect.**
