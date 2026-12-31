<div align="center">

# 🛡️ CampusShield

### A safer campus starts with one report.

A campus-focused phishing reporting and awareness platform that helps students report suspicious scholarship, examination, fee-payment, and internship messages — and helps administrators review and publish verified safety alerts.

<br/>

**Detect. Report. Protect.**

</div>

---

## Contents

- [Overview](#overview)
- [How It Works](#how-it-works)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Run and Test](#run-and-test)
- [Deployment](#deployment)
- [Security and Privacy](#security-and-privacy)
- [Database](#database)

---

## Overview

CampusShield gives students a straightforward way to submit suspicious messages and check the review status of their reports. Administrators can investigate submissions, classify their severity, and publish confirmed fraudulent reports to a public alerts feed.

The application uses **Python and Flask** for its backend and **MySQL 8+** as its primary database. The student-facing interface is built with HTML, CSS, and JavaScript.

## How It Works

```text
Student
   │
   ▼
Submit suspicious message
   │
   ▼
CampusShield stores the report in MySQL
   │
   ├── Student receives report ID + private tracking code
   │
   ▼
Administrator reviews the submission
   │
   ├── Pending ──► Awaiting review
   ├── Genuine ──► Not published as an alert
   └── Fraudulent ──► Published to public alerts
                              │
                              ▼
                       Campus awareness
```

## Features

### 🎓 Student portal
- Submit suspicious messages with category, sender, URL, and supporting context.
- Get a report reference ID and a one-time private tracking code.
- Track a report using both credentials.
- View the review status without exposing the original report details.
- Use client-side feedback and server-side validation.

### 🔎 Admin review
- Protected administrator sign-in using environment-configured credentials.
- Review submitted reports and status totals.
- Set a report to **Pending**, **Genuine**, or **Fraudulent**.
- Assign **Low**, **Medium**, or **High** severity.
- Confirm before publishing a report as fraudulent.
- Remove an alert from the public feed when its status changes away from Fraudulent.

### 📢 Public safety alerts
- Browse administrator-reviewed phishing alerts.
- Search by sender, category, URL, or message.
- Filter alerts by severity.
- Display suspicious URLs as non-clickable text to reduce accidental visits.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend structure | HTML5 |
| Styling | CSS3 |
| Frontend interactions | JavaScript |
| Backend | Python 3, Flask |
| Database | MySQL 8+ |
| Production server | Gunicorn |
| Automated testing | Pytest, GitHub Actions |
| Local database | Docker Compose |

> MySQL is the primary application database. SQLite is not used by the running application.

## Project Structure

```text
campus-shield/
├── .github/workflows/
│   └── mysql-tests.yml
├── app/
│   ├── routes/
│   │   ├── main.py
│   │   ├── reports.py
│   │   └── admin.py
│   ├── static/
│   │   ├── css/style.css
│   │   └── js/app.js
│   ├── templates/
│   ├── __init__.py
│   └── database.py
├── database/
│   ├── schema.sql
│   └── init-test-db.sql
├── tests/
│   ├── conftest.py
│   └── test_flows.py
├── .env.example
├── compose.yaml
├── Procfile
├── railway.json
├── requirements.txt
├── requirements-dev.txt
├── run.py
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or later
- Docker Desktop with Docker Compose
- Git

### 1. Clone the repository

```bash
git clone https://github.com/kylie-69/campus-shield.git
cd campus-shield
```

### 2. Create your environment file

macOS / Linux:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

### 3. Start MySQL

```bash
docker compose up -d db
docker compose ps
```

The Compose setup starts MySQL 8 and prepares the application database and a separate test database.

If the test database was not initialized because an older Docker volume already existed, create it manually:

```bash
docker compose exec db mysql -uroot -p -e "CREATE DATABASE IF NOT EXISTS campus_shield_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

### 4. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements-dev.txt
```

### 6. Configure administrator credentials

Generate a password hash:

```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_STRONG_ADMIN_PASSWORD'))"
```

Add the generated hash to `ADMIN_PASSWORD_HASH` in `.env`. Set unique values for `SECRET_KEY`, `MYSQL_ROOT_PASSWORD`, and `MYSQL_PASSWORD`. Configure the `MYSQL_TEST_*` variables for the separate test database.

Never commit your real `.env` file or production credentials.

## Run and Test

Start the development server:

```bash
python run.py
```

The application is available at `http://127.0.0.1:5000`.

| Page | Local route |
|---|---|
| Student home | `/` |
| Submit a report | `/report` |
| Track a report | `/track` |
| Public alerts | `/alerts` |
| Admin login | `/admin/login` |
| Admin dashboard | `/admin/` |
| Health check | `/healthz` |

Run the checks:

```bash
python -m compileall -q app tests
node --check app/static/js/app.js
pytest -v
```

The integration tests use the separate `campus_shield_test` database. Do not point test configuration at production data.

The test suite covers page rendering, MySQL report storage, tracking-code hashing and privacy, admin authentication, alert publication, and database schema requirements.

## Deployment

The repository includes a `Procfile` and `railway.json` for a Gunicorn-based Railway deployment.

1. Create a Railway project from this GitHub repository.
2. Add a MySQL service to the project.
3. Configure `SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_PASSWORD_HASH`, and `COOKIE_SECURE=1` for the application service.
4. Map the MySQL service connection values to `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, `MYSQL_USER`, and `MYSQL_PASSWORD`. Railway's native `MYSQLHOST`, `MYSQLPORT`, `MYSQLDATABASE`, `MYSQLUSER`, and `MYSQLPASSWORD` names are also recognized.
5. Deploy and verify that `/healthz` returns HTTP 200.

A successful build is not, by itself, proof of a healthy production deployment. Confirm database connectivity and the live health check after deployment.

## Security and Privacy

- Administrator passwords are verified using Werkzeug password hashes; plaintext passwords do not belong in the repository.
- Student tracking codes are randomly generated. Only their SHA-256 hashes are stored.
- Both the report ID and private tracking code are required for status lookup.
- Tracking responses reveal status information, not the submitted message, sender, URL, reporter name, or private notes.
- Student forms and administrator actions use CSRF protection.
- Report confirmation and tracking responses use no-cache headers.
- Reported suspicious URLs are rendered as plain text, not active links.

**Before production use:** enforce HTTPS, use strong unique secrets, configure database backups and least-privilege database credentials, and add rate limiting to report submission, tracking lookup, and administrator login.

## Database

- MySQL 8+ is the live application database.
- Tables use InnoDB and `utf8mb4`.
- Application startup creates or upgrades the `reports` table.
- The canonical schema is maintained in `database/schema.sql`.
- Older SQLite prototype data is not imported automatically. Back up and migrate any records that must be retained before changing environments.
- Keep test data isolated from real or production records.

---

<div align="center">

**CampusShield — Detect. Report. Protect.**

Built to make campus communities more alert, informed, and safer.

</div>
