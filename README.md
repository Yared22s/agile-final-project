# Agile Final Project — Weekly Activity Reporting System

A Flask web application for tracking weekly activity reports and exporting
them to PDF or Word.

## Features

- **Role-based access**: Admin, Manager, and Employee roles
  - Employees create/edit their own weekly report entries
  - Managers view, filter, and export reports for their team
  - Admins manage users/teams and can view/export everything
- **Weekly report entries** with the columns:
  `Sr. No.`, `Planned Task for the Quarter`, `Planned Activities for the Week`,
  `Accomplishment`, `Status`, `Accomplishment Level`,
  `Reason for Underperformance`, `Way Forward`, `Planned for Next Week`,
  `Responsible`
- **Export to PDF or Word** for a given week or a custom date range,
  filterable by employee or team

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Database

By default the app uses a local SQLite file (`instance/app.db`) — no extra
setup required. To use PostgreSQL instead:

1. Start a local Postgres instance with Docker:
   ```bash
   docker compose up -d
   ```
   This runs Postgres 16 with database `weekly_reports`, user `app`,
   password `app`, exposed on `localhost:5432`, with data persisted in a
   named volume (`pgdata`) across restarts.

2. Copy `.env.example` to `.env` (already matches the docker-compose
   credentials):
   ```bash
   cp .env.example .env
   ```

3. Install dependencies (includes the `psycopg2-binary` Postgres driver)
   and continue as normal — `app/config.py` automatically picks up
   `DATABASE_URL` from `.env`:
   ```bash
   pip install -r requirements.txt
   python seed.py
   python run.py
   ```

To point at any other Postgres instance (e.g. a managed one when hosting),
just set `DATABASE_URL` accordingly, e.g.
`postgresql://user:pass@host:5432/dbname`.

## Initialize the database with demo data

```bash
python seed.py
```

This creates demo accounts:

| Role     | Email                  | Password    |
|----------|-------------------------|-------------|
| Admin    | admin@example.com       | admin123    |
| Manager  | manager@example.com     | manager123  |
| Employee | employee1@example.com   | employee123 |
| Employee | employee2@example.com   | employee123 |

## Run the app

```bash
python run.py
```

Visit http://127.0.0.1:5000 and log in with one of the demo accounts.

### Serving on your local network / production-style

`python run.py` uses Flask's built-in dev server, which isn't meant for
multiple concurrent users. To serve with
[waitress](https://docs.pylonsproject.org/projects/waitress/) instead
(pure-Python, no extra system dependencies):

```bash
python serve.py
```

This binds to `0.0.0.0:5000` by default, so others on your network can
reach it at `http://<your-machine's-LAN-IP>:5000`. Override with the `HOST`
and `PORT` environment variables if needed.

## Run tests

```bash
pytest
```

## Project structure

```
app/
  auth/       login/logout
  admin/      user & team management (admin only)
  reports/    weekly report entry CRUD, filtering
  export/     PDF (reportlab) and Word (python-docx) export
  models.py   User, Team, WeeklyReportEntry
  templates/  Jinja2 templates
  static/     CSS
seed.py       demo data loader
run.py        app entry point (Flask dev server)
serve.py      production-style entry point (waitress)
tests/        pytest suite
docker-compose.yml  local PostgreSQL for development
.env.example  environment variable template (copy to .env)
```
