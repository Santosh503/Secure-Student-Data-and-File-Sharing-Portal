# Secure Student Data & File Sharing Portal

A first-stage university portal built with Flask, PostgreSQL, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Bootstrap 5, and Jinja2.

## Features

- Student and teacher sign-in, with POST-based sign-out. Student and teacher accounts are provisioned by the administrator. Passwords are stored as Werkzeug password hashes; sessions use Flask-Login.
- CSRF protection on forms and state-changing requests, secure/HTTP-only session cookie settings, and a 12-character minimum password length.
- Three backend-enforced roles:
  - **Administrator:** manage student records, activate/deactivate them, and create teacher accounts.
  - **Teacher:** browse, search, filter, and view student records.
  - **Student:** view their own dashboard and linked profile only.
- Separate role dashboards with PostgreSQL-backed statistics.
- Student search, status filters, pagination, and create/read/update/deactivate operations.
- Responsive Bootstrap-based interface.

Student, teacher, and administrator accounts must use a Kathmandu University email address ending in `@kusoed.edu.np`. Create the first administrator from the command line; administrators can provision student and teacher accounts in the portal.

## Requirements

- Python 3.10 or newer
- PostgreSQL

## Setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create a PostgreSQL database if you do not already have one:

   ```bash
   createdb secure_student_portal
   ```

4. Configure the existing environment-based settings in a local `.env` file:

   ```dotenv
   SECRET_KEY=replace-with-a-random-secret
   DATABASE_URL=postgresql+psycopg://postgres:your-password@localhost:5432/secure_student_portal
   SESSION_COOKIE_SECURE=false
   ```

   Generate a key with `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Keep `.env` private and never commit it. Preserve your existing `DATABASE_URL` if PostgreSQL is already configured. Set `SESSION_COOKIE_SECURE=true` when serving the application over HTTPS.

5. Create the tables and first administrator:

   ```bash
   flask --app run.py init-db
   flask --app run.py create-admin
   ```

   The administrator setup prompts for a name, email, and password. Use a password with at least 12 characters.

6. (Optional) Seed demo accounts for local development:

   ```bash
   DEMO_SEEDING_ENABLED=true python seed.py
   ```

   This resets the following demo accounts and student profile each time it runs. These deliberately simple credentials are for local testing only; do not enable demo seeding in production.

   | Role | Email | Password |
   | --- | --- | --- |
   | Administrator | `admin@kusoed.edu.np` | `admin!` |
   | Teacher | `teacher@kusoed.edu.np` | `teacher` |
   | Student | `student@kusoed.edu.np` | `student` |

7. Start the development server:

   ```bash
   flask --app run.py run
   ```

   Open `http://127.0.0.1:5000`. Administrators create student accounts from **Students** and teacher accounts from **Teacher accounts**.

`init-db` is intended for a fresh installation. For subsequent schema changes, use the existing Flask-Migrate integration (`flask --app run.py db migrate -m "describe change"` followed by `flask --app run.py db upgrade`).

Student study level is stored as a semester (1–8). On a database created before this change, preserve existing values and rename the column once before starting the updated app:

```sql
ALTER TABLE student RENAME COLUMN year_of_study TO semester;
```

The configured development database has already had this rename applied.

## Tests

Run the application tests against an isolated in-memory SQLite database:

```bash
python -m unittest discover -s tests -v
```

The test database is separate from the configured PostgreSQL database.
