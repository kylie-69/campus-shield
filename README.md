# CampusShield 🛡️
### Campus Phishing Reporter

CampusShield is a campus-focused phishing reporting portal. Students can submit suspicious scholarship, exam, fee-payment, and internship messages. Administrators review submissions, and confirmed fraudulent reports are published as public safety alerts.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend structure | HTML5 |
| Styling | CSS3 |
| Frontend interactions | JavaScript |
| Backend | Python 3 + Flask |
| Database | MySQL 8+ |

The application uses **MySQL as its primary database**. SQLite is not used by the running application.

## Features

### Student portal
- Submit suspicious messages with a category, sender, URL, and context.
- Server-side validation, plus JavaScript validation and live character counters.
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
├── app/
│   ├── routes/
│   │   ├── main.py
│   │   ├── reports.py
│   │   └── admin.py
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       └── app.js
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
│   └── schema.sql
├── .env.example
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

## Setup

### 1. Install Python dependencies

Use Python 3.10 or later.

```bash
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

### 2. Create the MySQL database and user

Run the following in MySQL as a database administrator. Replace the example password with a strong, unique password.

```sql
CREATE DATABASE campus_shield
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'campus_user'@'localhost'
  IDENTIFIED BY 'replace-with-a-strong-password';

GRANT ALL PRIVILEGES ON campus_shield.* TO 'campus_user'@'localhost';

FLUSH PRIVILEGES;
```

The Flask application creates or upgrades the `reports` table at startup. The matching SQL definition is also provided in `database/schema.sql` for manual setup or review. To apply it manually:

```bash
mysql -u campus_user -p campus_shield < database/schema.sql
```

### 3. Configure environment variables

Copy `.env.example` to `.env`, then fill in your own values. The `.env` file is ignored by Git and must never be committed.

Generate an administrator password hash:

```bash
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_STRONG_ADMIN_PASSWORD'))"
```

Paste the generated hash into `ADMIN_PASSWORD_HASH` in your `.env` file. Configure these values:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
ADMIN_USERNAME=campus-admin
ADMIN_PASSWORD_HASH=paste-generated-password-hash
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=campus_shield
MYSQL_USER=campus_user
MYSQL_PASSWORD=your-mysql-user-password
COOKIE_SECURE=0
```

For an HTTPS deployment, set `COOKIE_SECURE=1`.

### 4. Start CampusShield

```bash
python run.py
```

Open these routes locally:

| Page | URL |
|---|---|
| Student home | http://127.0.0.1:5000/ |
| Submit a report | http://127.0.0.1:5000/report |
| Track a report | http://127.0.0.1:5000/track |
| Verified alerts | http://127.0.0.1:5000/alerts |
| Admin login | http://127.0.0.1:5000/admin/login |
| Admin dashboard | http://127.0.0.1:5000/admin/ |

## Database Notes

- MySQL is the application's live database. Configure a reachable MySQL server before starting Flask.
- The schema uses InnoDB and utf8mb4.
- The app checks and adds the severity, publication timestamp, and tracking-token hash columns when upgrading an older MySQL reports table.
- Older SQLite data from an earlier prototype is not automatically imported. Export and migrate any data that must be retained before switching environments.

## Security Notes

- The administrator password is stored as a Werkzeug password hash in environment configuration, not as plaintext in the repository.
- Student tracking codes are randomly generated. Only the SHA-256 hash is stored in MySQL.
- Both the report ID and private tracking code are required to view a report status.
- Tracking results do not expose the submitted message, sender, URL, reporter name, or private notes.
- Report confirmation and tracking responses use no-cache headers.
- Student forms and admin actions use CSRF tokens.
- Before public deployment, add rate limiting to report submissions, tracking lookups, and admin login; use HTTPS; set strong secrets; and configure MySQL backups and least-privilege credentials.

## Testing Status

The repository files have been updated for the MySQL stack. Runtime and end-to-end testing still need to be run against a configured MySQL server before the project is presented as fully tested.

---
**CampusShield — Detect. Report. Protect.**
