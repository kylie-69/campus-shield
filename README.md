# CampusShield 🛡️
### Campus Phishing Reporter

A web-based campus phishing reporting platform where students can report suspicious messages, administrators can review reports, and verified alerts can help protect the campus community.

## Problem
Students often receive fake messages about scholarships, exam results, fee payments, internships, and other campus-related updates. They may not know whether a message is genuine or where to report it.

## Current Features
- Responsive landing page and phishing awareness tips
- Student report form with optional reporter name
- Report categories for scholarships, exam results, fee payments, internships, and other messages
- Server-side validation for submitted reports
- SQLite storage with a unique report reference ID
- Submission confirmation page
- CSRF token validation for the report form

## Technology
- **Frontend:** HTML and CSS
- **Backend:** Python with Flask
- **Database:** SQLite

## Project Structure
```
campus-shield/
├── app/
│   ├── static/
│   │   └── css/style.css
│   ├── templates/
│   │   ├── index.html
│   │   ├── report.html
│   │   └── report_success.html
│   ├── routes/
│   │   ├── main.py
│   │   └── reports.py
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

4. Set a strong secret key in your environment before running outside local development:

   **Windows PowerShell**
   ```powershell
   $env:SECRET_KEY="replace-with-a-long-random-secret"
   ```

   **macOS / Linux**
   ```bash
   export SECRET_KEY="replace-with-a-long-random-secret"
   ```

5. Start the app:

   ```bash
   python run.py
   ```

6. Open http://127.0.0.1:5000 in your browser.

The SQLite database is created automatically at `instance/campus_shield.sqlite3` on first startup.

## Important Notes
- Do not submit passwords, OTPs, bank details, or other secret credentials in a report.
- Submitted reports are currently stored locally in SQLite and are awaiting manual administrator review.
- The administrator dashboard, report status management, verified-alert feed, and production deployment are planned next.
- Before public deployment, configure a strong `SECRET_KEY`, HTTPS, production hosting, and appropriate database backups.

---
**CampusShield — Detect. Report. Protect.**
