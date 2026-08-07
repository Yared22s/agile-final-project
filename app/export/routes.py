from datetime import date, timedelta

from flask import Blueprint, abort, render_template, request, send_file
from flask_login import current_user, login_required

from app.export.docx_export import build_docx
from app.export.forms import ExportFilterForm
from app.export.pdf_export import build_pdf
from app.models import Team, User, WeeklyReportEntry, monday_of
from app.reports.routes import visible_users_for

export_bp = Blueprint("export", __name__, url_prefix="/export")


def _parse_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def get_filtered_entries(user, start_date=None, end_date=None, employee_id=None, team_id=None):
    """Entries visible to `user`, optionally bounded by week_start and/or filtered
    to a specific employee/team. A missing start_date/end_date leaves that side
    of the range open, so passing neither exports every entry."""
    visible_users = visible_users_for(user)
    visible_ids = {u.id for u in visible_users}

    allowed_ids = visible_ids
    if employee_id:
        allowed_ids = allowed_ids & {employee_id}
    if team_id:
        team_member_ids = {u.id for u in User.query.filter_by(team_id=team_id).all()}
        allowed_ids = allowed_ids & team_member_ids

    if not allowed_ids:
        return []

    query = WeeklyReportEntry.query.filter(WeeklyReportEntry.user_id.in_(allowed_ids))
    if start_date:
        query = query.filter(WeeklyReportEntry.week_start >= monday_of(start_date))
    if end_date:
        query = query.filter(WeeklyReportEntry.week_start <= end_date)

    entries = query.order_by(WeeklyReportEntry.week_start, WeeklyReportEntry.user_id).all()
    return entries


@export_bp.route("/")
@login_required
def export_home():
    visible_users = visible_users_for(current_user)
    form = ExportFilterForm(meta={"csrf": False})
    form.employee_id.choices = [(0, "All")] + [(u.id, u.name) for u in visible_users]

    if current_user.is_admin:
        team_choices = [(0, "All")] + [(t.id, t.name) for t in Team.query.order_by(Team.name).all()]
    elif current_user.is_manager:
        team_choices = [(0, "All")] + [(t.id, t.name) for t in current_user.managed_teams]
    else:
        team_choices = [(0, "All")]
    form.team_id.choices = team_choices

    today = date.today()
    default_start = monday_of(today)
    default_end = default_start + timedelta(days=6)
    form.start_date.data = default_start
    form.end_date.data = default_end

    return render_template("export/filter.html", form=form)


@export_bp.route("/pdf")
@login_required
def export_pdf():
    return _export("pdf")


@export_bp.route("/docx")
@login_required
def export_docx():
    return _export("docx")


def _export(fmt):
    start_date = _parse_date(request.args.get("start_date"))
    end_date = _parse_date(request.args.get("end_date"))
    if start_date and end_date and end_date < start_date:
        abort(400, description="End date must be on or after start date.")

    employee_id = request.args.get("employee_id", type=int) or None
    team_id = request.args.get("team_id", type=int) or None

    if not current_user.is_admin and not current_user.is_manager:
        employee_id = current_user.id
        team_id = None

    entries = get_filtered_entries(current_user, start_date, end_date, employee_id, team_id)

    title = "Weekly Activity Report"
    if start_date and end_date:
        subtitle = f"Period: {start_date.strftime('%b %d, %Y')} - {end_date.strftime('%b %d, %Y')}"
    elif start_date:
        subtitle = f"Period: From {start_date.strftime('%b %d, %Y')}"
    elif end_date:
        subtitle = f"Period: Through {end_date.strftime('%b %d, %Y')}"
    else:
        subtitle = "Period: All Dates"
    if employee_id:
        emp = next((u for u in visible_users_for(current_user) if u.id == employee_id), None)
        if emp:
            subtitle += f" | Employee: {emp.name}"
    if team_id:
        team = next((t for t in Team.query.all() if t.id == team_id), None)
        if team:
            subtitle += f" | Team: {team.name}"

    if start_date and end_date:
        filename_period = f"{start_date.isoformat()}_to_{end_date.isoformat()}"
    elif start_date:
        filename_period = f"from_{start_date.isoformat()}"
    elif end_date:
        filename_period = f"through_{end_date.isoformat()}"
    else:
        filename_period = "all"

    if fmt == "pdf":
        buffer = build_pdf(entries, title, subtitle)
        return send_file(
            buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"weekly_activity_report_{filename_period}.pdf",
        )

    buffer = build_docx(entries, title, subtitle)
    return send_file(
        buffer,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        as_attachment=True,
        download_name=f"weekly_activity_report_{filename_period}.docx",
    )
