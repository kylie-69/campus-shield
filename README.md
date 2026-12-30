# CampusShield 🛡️
### Campus Phishing Reporter

A web-based campus phishing reporting platform where students can report suspicious messages, administrators can review reports, and verified alerts can help protect the campus community.

## Current Features
- Responsive landing page and phishing awareness tips
- Student report form with optional reporter name
- Report categories for scholarships, exam results, fee payments, internships, and other messages
- Server-side validation and CSRF protection for submissions
- SQLite storage with a unique report reference ID
- Submission confirmation page
- Protected admin sign-in using environment-configured credentials
- Admin dashboard with report totals and submitted report details
- Admin review actions to mark reports as Pending, Genuine, or Fraudulent
- CSRF protection for admin login, status updates, and logout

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
│   │   ├── admin_login.html
│   │   └── admin_dashboard.html
│   ├── routes/
│   │   ├── main.py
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

7. Open http://127.0.0.1:5000 for the student site or http://127.0.0.1:5000/admin/login for administrator sign-in.

The SQLite database is created automatically at `instance/campus_shield.sqlite3` on first startup.

## Deployment and Security Notes
- Set a long, unique `SECRET_KEY` and a password hash in the hosting provider's environment settings. Never commit real credentials or plaintext passwords.
- Set `COOKIE_SECURE=1` when the site is served over HTTPS.
- The admin login currently has no rate limiter; add one before exposing it to the public internet.
- SQLite is suitable for local development and a small demo. Use persistent storage and backups in deployment, or migrate to a managed database for multi-instance hosting.
- Do not submit passwords, OTPs, bank details, or other secret credentials in a report.
- The verified-alert feed, report tracking for students, and production deployment remain planned improvements.

---
**CampusShield — Detect. Report. Protect.**
