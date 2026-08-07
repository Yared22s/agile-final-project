"""Seed the database with demo users, a team, and sample weekly report entries.

Usage: python seed.py
"""
from datetime import timedelta

from app import create_app
from app.extensions import db
from app.models import ROLE_ADMIN, ROLE_EMPLOYEE, ROLE_MANAGER, Team, User, WeeklyReportEntry, monday_of
from datetime import date

app = create_app()

with app.app_context():
    db.create_all()

    if User.query.first() is not None:
        print("Database already has users; skipping seed.")
    else:
        admin = User(name="Alice Admin", email="admin@example.com", role=ROLE_ADMIN)
        admin.set_password("admin123")

        manager = User(name="Mia Manager", email="manager@example.com", role=ROLE_MANAGER)
        manager.set_password("manager123")

        db.session.add_all([admin, manager])
        db.session.flush()

        team = Team(name="Engineering", manager_id=manager.id)
        db.session.add(team)
        db.session.flush()

        manager.team_id = team.id

        employee1 = User(
            name="Ethan Employee",
            email="employee1@example.com",
            role=ROLE_EMPLOYEE,
            team_id=team.id,
        )
        employee1.set_password("employee123")

        employee2 = User(
            name="Emma Employee",
            email="employee2@example.com",
            role=ROLE_EMPLOYEE,
            team_id=team.id,
        )
        employee2.set_password("employee123")

        db.session.add_all([employee1, employee2])
        db.session.commit()

        this_week = monday_of(date.today())
        last_week = this_week - timedelta(days=7)

        sample_entries = [
            WeeklyReportEntry(
                user_id=employee1.id,
                week_start=last_week,
                planned_task_quarter="Deliver customer reporting module for Q3",
                planned_activities_week="Build report list view and CRUD for entries",
                accomplishment="Completed CRUD screens and unit tests",
                status="completed",
                accomplishment_level="fully_accomplished",
                reason_underperformance="",
                way_forward="Move to export feature next",
                planned_next_week="Implement PDF/Word export",
            ),
            WeeklyReportEntry(
                user_id=employee1.id,
                week_start=this_week,
                planned_task_quarter="Deliver customer reporting module for Q3",
                planned_activities_week="Implement PDF/Word export",
                accomplishment="PDF export completed, Word export in progress",
                status="in_progress",
                accomplishment_level="partially_accomplished",
                reason_underperformance="Docx styling took longer than estimated",
                way_forward="Finish docx export and add tests",
                planned_next_week="Finalize export tests and polish UI",
            ),
            WeeklyReportEntry(
                user_id=employee2.id,
                week_start=this_week,
                planned_task_quarter="Improve onboarding flow for new users",
                planned_activities_week="Design onboarding wireframes",
                accomplishment="Wireframes reviewed with manager",
                status="completed",
                accomplishment_level="fully_accomplished",
                reason_underperformance="",
                way_forward="Begin implementation next sprint",
                planned_next_week="Start onboarding UI implementation",
            ),
        ]
        db.session.add_all(sample_entries)
        db.session.commit()

        print("Seed data created:")
        print("  Admin:    admin@example.com / admin123")
        print("  Manager:  manager@example.com / manager123")
        print("  Employee: employee1@example.com / employee123")
        print("  Employee: employee2@example.com / employee123")
