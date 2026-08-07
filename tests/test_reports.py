from datetime import date

from app.models import WeeklyReportEntry
from tests.conftest import login


def entry_payload(**overrides):
    payload = {
        "week_start": "2026-08-03",
        "planned_task_quarter": "Ship Q3 feature",
        "planned_activities_week": "Build API",
        "accomplishment": "API built",
        "status": "completed",
        "accomplishment_level": "fully_accomplished",
        "reason_underperformance": "",
        "way_forward": "Move to next task",
        "planned_next_week": "Write tests",
        "submit": "Save Entry",
    }
    payload.update(overrides)
    return payload


def test_employee_can_create_own_entry(client, db, users):
    login(client, "employee@test.com")
    resp = client.post(
        "/reports/new",
        data=entry_payload(responsible_id=str(users["employee"].id)),
        follow_redirects=True,
    )
    assert resp.status_code == 200
    entries = WeeklyReportEntry.query.filter_by(user_id=users["employee"].id).all()
    assert len(entries) == 1
    assert entries[0].planned_task_quarter == "Ship Q3 feature"


def test_employee_cannot_assign_entry_to_other_user(client, db, users):
    login(client, "employee@test.com")
    resp = client.post(
        "/reports/new",
        data=entry_payload(responsible_id=str(users["other_employee"].id)),
    )
    # WTForms rejects the out-of-choice value during validation (the
    # SelectField only offers the employee's own id), so the form is
    # re-rendered with an error rather than raising 403 directly. Either
    # way, no entry should be created for the other user.
    assert resp.status_code == 200
    assert WeeklyReportEntry.query.filter_by(user_id=users["other_employee"].id).count() == 0


def test_employee_cannot_edit_others_entry(client, db, users):
    entry = WeeklyReportEntry(
        user_id=users["other_employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="Other's task",
        planned_activities_week="Other's activity",
        status="in_progress",
    )
    db.session.add(entry)
    db.session.commit()

    login(client, "employee@test.com")
    resp = client.get(f"/reports/{entry.id}/edit")
    assert resp.status_code == 403


def test_manager_sees_team_members_but_not_outsiders(client, db, users):
    team_entry = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="Team task",
        planned_activities_week="Team activity",
        status="in_progress",
    )
    outsider_entry = WeeklyReportEntry(
        user_id=users["other_employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="Outsider task",
        planned_activities_week="Outsider activity",
        status="in_progress",
    )
    db.session.add_all([team_entry, outsider_entry])
    db.session.commit()

    login(client, "manager@test.com")
    resp = client.get("/reports/")
    assert resp.status_code == 200
    assert b"Team task" in resp.data
    assert b"Outsider task" not in resp.data

    # Manager can edit a team member's entry
    edit_resp = client.get(f"/reports/{team_entry.id}/edit")
    assert edit_resp.status_code == 200

    # But not an outsider's entry
    forbidden_resp = client.get(f"/reports/{outsider_entry.id}/edit")
    assert forbidden_resp.status_code == 403


def test_admin_sees_all_entries(client, db, users):
    e1 = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="A",
        planned_activities_week="A activity",
        status="completed",
    )
    e2 = WeeklyReportEntry(
        user_id=users["other_employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="B",
        planned_activities_week="B activity",
        status="completed",
    )
    db.session.add_all([e1, e2])
    db.session.commit()

    login(client, "admin@test.com")
    resp = client.get("/reports/")
    assert b"A activity" in resp.data
    assert b"B activity" in resp.data


def test_login_required_redirects(client):
    resp = client.get("/reports/", follow_redirects=False)
    assert resp.status_code == 302
