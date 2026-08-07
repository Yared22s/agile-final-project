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
run.py        app entry point
tests/        pytest suite
```
