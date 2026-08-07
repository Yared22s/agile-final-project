from datetime import date

from app.models import WeeklyReportEntry
from tests.conftest import login


def test_export_requires_login(client):
    resp = client.get("/export/pdf", follow_redirects=False)
    assert resp.status_code == 302


def test_pdf_export_returns_pdf(client, db, users):
    entry = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="Task",
        planned_activities_week="Activity",
        status="completed",
    )
    db.session.add(entry)
    db.session.commit()

    login(client, "employee@test.com")
    resp = client.get("/export/pdf?start_date=2026-08-03&end_date=2026-08-09")
    assert resp.status_code == 200
    assert resp.mimetype == "application/pdf"
    assert resp.data.startswith(b"%PDF")


def test_docx_export_returns_docx(client, db, users):
    entry = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="Task",
        planned_activities_week="Activity",
        status="completed",
    )
    db.session.add(entry)
    db.session.commit()

    login(client, "employee@test.com")
    resp = client.get("/export/docx?start_date=2026-08-03&end_date=2026-08-09")
    assert resp.status_code == 200
    assert (
        resp.mimetype
        == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    # docx files are zip archives, which start with the "PK" signature
    assert resp.data[:2] == b"PK"


def test_employee_export_excludes_other_users_entries(client, db, users):
    own_entry = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="Mine",
        planned_activities_week="My activity",
        status="completed",
    )
    other_entry = WeeklyReportEntry(
        user_id=users["other_employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="NotMine",
        planned_activities_week="Not my activity",
        status="completed",
    )
    db.session.add_all([own_entry, other_entry])
    db.session.commit()

    login(client, "employee@test.com")
    resp = client.get("/export/docx?start_date=2026-08-03&end_date=2026-08-09")
    assert resp.status_code == 200

    from io import BytesIO

    from docx import Document

    document = Document(BytesIO(resp.data))
    table_text = "\n".join(cell.text for row in document.tables[0].rows for cell in row.cells)
    assert "Mine" in table_text
    assert "NotMine" not in table_text


def test_export_without_date_range_includes_all_entries(client, db, users):
    old_entry = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 1, 5),
        planned_task_quarter="OldTask",
        planned_activities_week="Activity",
        status="completed",
    )
    recent_entry = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="RecentTask",
        planned_activities_week="Activity",
        status="in_progress",
    )
    db.session.add_all([old_entry, recent_entry])
    db.session.commit()

    login(client, "employee@test.com")
    # No start_date/end_date at all -> should export every entry regardless of week.
    resp = client.get("/export/docx")
    assert resp.status_code == 200

    from io import BytesIO

    from docx import Document

    document = Document(BytesIO(resp.data))
    table_text = "\n".join(cell.text for row in document.tables[0].rows for cell in row.cells)
    assert "OldTask" in table_text
    assert "RecentTask" in table_text
    assert "Completed" in table_text
    assert "In Progress" in table_text


def test_export_date_range_excludes_out_of_range_entries(client, db, users):
    in_range = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 8, 3),
        planned_task_quarter="InRange",
        planned_activities_week="Activity",
        status="completed",
    )
    out_of_range = WeeklyReportEntry(
        user_id=users["employee"].id,
        week_start=date(2026, 7, 6),
        planned_task_quarter="OutOfRange",
        planned_activities_week="Activity",
        status="completed",
    )
    db.session.add_all([in_range, out_of_range])
    db.session.commit()

    login(client, "employee@test.com")
    resp = client.get("/export/docx?start_date=2026-08-03&end_date=2026-08-09")

    from io import BytesIO

    from docx import Document

    document = Document(BytesIO(resp.data))
    table_text = "\n".join(cell.text for row in document.tables[0].rows for cell in row.cells)
    assert "InRange" in table_text
    assert "OutOfRange" not in table_text
