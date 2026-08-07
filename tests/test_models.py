from datetime import date

from app.models import ROLE_EMPLOYEE, User, WeeklyReportEntry, monday_of


def test_monday_of_returns_start_of_week():
    # Thursday Aug 6 2026 -> Monday Aug 3 2026 (ISO weekday Mon=0)
    assert monday_of(date(2026, 8, 6)) == date(2026, 8, 3)
    # Already a Monday
    assert monday_of(date(2026, 8, 3)) == date(2026, 8, 3)


def test_password_hashing(db):
    user = User(name="Test", email="pw@test.com", role=ROLE_EMPLOYEE)
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()

    assert user.password_hash != "secret123"
    assert user.check_password("secret123") is True
    assert user.check_password("wrong") is False


def test_entry_labels_and_week_end(db, users):
    entry = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="Task",
        planned_activities_week="Activity",
        status="completed",
        accomplishment_level="fully_accomplished",
    )
    db.session.add(entry)
    db.session.commit()

    assert entry.week_end == date(2026, 8, 9)
    assert entry.status_label == "Completed"
    assert entry.accomplishment_level_label == "Fully Accomplished"
