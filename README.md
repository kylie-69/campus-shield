# CampusShield 🛡️
### Campus Phishing Reporter

A web-based campus phishing reporting platform where students can report suspicious messages, administrators can review reports, and verified alerts can help protect the campus community.

## Current Features
- Responsive landing page and phishing awareness tips
- Student report form with optional reporter name
- Report categories for scholarships, exam results, fee payments, internships, and other messages
- Server-side validation and CSRF protection for submissions
- SQLite storage with a unique report reference ID
- One-time private tracking code issued after each new report
- SHA-256 hash storage for tracking codes (the raw code is not stored in SQLite)
- Private student report lookup requiring both report ID and tracking code
- Tracking results expose only report ID, category, submission date, and review status
- Protected admin sign-in using environment-configured credentials
- Admin dashboard with report totals and submitted report details
- Admin review actions to mark reports as Pending, Genuine, or Fraudulent
- Admin-selected Low, Medium, or High severity for reports
- Reports marked Fraudulent by an administrator are published to the public verified-alert page
- Reports changed to Pending or Genuine are removed from public alerts
- Public alert search and severity filters
- CSRF protection for admin login, status updates, logout, report submission, and report tracking

## Technology
- **Frontend:** HTML and CSS
- **Backend:** Python with Flask
- **Database:** SQLite

## Project Structure
```
campus-shield/
├── app/
│   ├── static/css/style.css
│   ├── templates/
│   │   ├── index.html
│   │   ├── report.html
│   │   ├── report_success.html
│   │   ├── report_tracking.html
│   │   ├── admin_login.html
│   │   ├── admin_dashboard.html
│   │   └── alerts.html
│   ├── routes/
│   │   ├── index.py
│   │   ├── reports.py
│   │   └── admin.py
│   ├── database.py
│   └── __init__.py
├── instance/                 # Local SQLite database (not committed)
├── run.py
├── requirements.txt
└── README.md
```

## Run Locally
1. Install Python 3.10 or later.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Generate a password hash. Replace the sample phrase with a strong password of your own:

   ```bash
   python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_STRONG_PASSWORD'))"
   ```

5. Configure environment variables before starting the app.

   **Windows PowerShell**
   ```powershell
   $env:SECRET_KEY="replace-with-a-long-random-secret"
   $env:ADMIN_USERNAME="campus-admin"
   $env:ADMIN_PASSWORD_HASH="paste-the-generated-password-hash"
   ```

   **macOS / Linux**
   ```bash
   export SECRET_KEY="replace-with-a-long-random-secret"
   export ADMIN_USERNAME="campus-admin"
   export ADMIN_PASSWORD_HASH="paste-the-generated-password-hash"
   ```

6. Start the app:

   ```bash
   python run.py
   ```

7. Open these pages:
   - Student home: http://127.0.0.1:5000
   - Submit report: http://127.0.0.1:5000/report
   - Track report: http://127.0.0.1:5000/track
   - Verified alerts: http://127.0.0.1:5000/alerts
   - Admin sign-in: http://127.0.0.1:5000/admin/login

The SQLite database is created automatically at `instance/campus_shield.sqlite3` on first startup. Existing databases are migrated automatically to add alert severity, publication timestamp, and private tracking-token hash fields. Existing reports submitted before private tracking was introduced do not have a tracking code and cannot be looked up through the new tracking page.

## Student Report Tracking
- Each newly submitted report receives a cryptographically random private tracking code.
- The student sees the code once on the submission confirmation page. Save it immediately; it cannot be recovered.
- Only a SHA-256 hash of the tracking code is stored in SQLite.
- To look up a report, students must provide both the report ID and the private tracking code.
- The lookup page reveals only the report ID, category, submission date, and review status. It does not expose the submitted message, sender, URL, reporter name, or private notes.
- The report confirmation and tracking pages are sent with no-cache headers.
- A report ID alone is not sufficient to view its status.

## Alert Publishing Rules
- Only reports with status **Fraudulent** and a publication timestamp appear publicly.
- The admin chooses Low, Medium, or High severity when saving a report review.
- Changing a report to Pending or Genuine removes it from the public alerts feed.
- Suspicious URLs on the public alerts page are displayed as plain text, not clickable links.

## Deployment and Security Notes
- Set a long, unique `SECRET_KEY` and a password hash in the hosting provider's environment settings. Never commit real credentials or plaintext passwords.
- Set `COOKIE_SECURE=1` when the site is served over HTTPS.
- Add request rate limiting to public report submission, tracking lookups, and admin login before exposing the app to the public internet.
- SQLite is suitable for local development and a small demo. Use persistent storage and backups in deployment, or migrate to a managed database for multi-instance hosting.
- Do not submit passwords, OTPs, bank details, or other secret credentials in a report.
- Runtime and end-to-end tests should be completed before public deployment.

---
**CampusShield — Detect. Report. Protect.**
