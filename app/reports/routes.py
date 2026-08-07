from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import ROLE_ADMIN, ROLE_MANAGER, Team, User, WeeklyReportEntry, monday_of
from app.reports.forms import ReportEntryForm, ReportFilterForm

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


def visible_users_for(user):
    """Users whose entries `user` is allowed to see/manage."""
    if user.is_admin:
        return User.query.order_by(User.name).all()
    if user.is_manager:
        team_ids = [t.id for t in user.managed_teams]
        members = User.query.filter(User.team_id.in_(team_ids)).order_by(User.name).all() if team_ids else []
        if user not in members:
            members.append(user)
        return sorted(members, key=lambda u: u.name)
    return [user]


def can_manage_entry(user, entry):
    if user.is_admin:
        return True
    if entry.user_id == user.id:
        return True
    if user.is_manager:
        visible_ids = {u.id for u in visible_users_for(user)}
        return entry.user_id in visible_ids
    return False


@reports_bp.route("/")
@login_required
def list_entries():
    visible_users = visible_users_for(current_user)
    visible_user_ids = [u.id for u in visible_users]

    form = ReportFilterForm(request.args, meta={"csrf": False})
    form.employee_id.choices = [(0, "All")] + [(u.id, u.name) for u in visible_users]
    form.team_id.choices = [(0, "All")] + [(t.id, t.name) for t in Team.query.order_by(Team.name).all()]

    query = WeeklyReportEntry.query.filter(WeeklyReportEntry.user_id.in_(visible_user_ids or [-1]))

    employee_id = request.args.get("employee_id", type=int)
    if employee_id:
        query = query.filter(WeeklyReportEntry.user_id == employee_id)

    team_id = request.args.get("team_id", type=int)
    if team_id:
        team_member_ids = [u.id for u in User.query.filter_by(team_id=team_id).all()]
        query = query.filter(WeeklyReportEntry.user_id.in_(team_member_ids or [-1]))

    week_start_arg = request.args.get("week_start")
    if week_start_arg:
        from datetime import date as date_cls

        try:
            week_start = monday_of(date_cls.fromisoformat(week_start_arg))
            query = query.filter(WeeklyReportEntry.week_start == week_start)
        except ValueError:
            pass

    entries = query.order_by(WeeklyReportEntry.week_start.desc(), WeeklyReportEntry.user_id).all()

    return render_template(
        "reports/list.html",
        entries=entries,
        form=form,
        can_manage_entry=can_manage_entry,
    )


@reports_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_entry():
    visible_users = visible_users_for(current_user)
    form = ReportEntryForm()
    form.responsible_id.choices = [(u.id, u.name) for u in visible_users]

    if request.method == "GET":
        form.responsible_id.data = current_user.id

    if form.validate_on_submit():
        if form.responsible_id.data not in [u.id for u in visible_users]:
            abort(403)

        entry = WeeklyReportEntry(
            user_id=form.responsible_id.data,
            week_start=monday_of(form.week_start.data),
            planned_task_quarter=form.planned_task_quarter.data.strip(),
            planned_activities_week=form.planned_activities_week.data.strip(),
            accomplishment=(form.accomplishment.data or "").strip(),
            status=form.status.data,
            accomplishment_level=form.accomplishment_level.data or None,
            reason_underperformance=(form.reason_underperformance.data or "").strip(),
            way_forward=(form.way_forward.data or "").strip(),
            planned_next_week=(form.planned_next_week.data or "").strip(),
        )
        db.session.add(entry)
        db.session.commit()
        flash("Weekly report entry added.", "success")
        return redirect(url_for("reports.list_entries"))

    return render_template("reports/form.html", form=form, title="New Weekly Report Entry")


@reports_bp.route("/<int:entry_id>/edit", methods=["GET", "POST"])
@login_required
def edit_entry(entry_id):
    entry = db.session.get(WeeklyReportEntry, entry_id)
    if entry is None:
        abort(404)
    if not can_manage_entry(current_user, entry):
        abort(403)

    visible_users = visible_users_for(current_user)
    form = ReportEntryForm(obj=entry)
    form.responsible_id.choices = [(u.id, u.name) for u in visible_users]
    if request.method == "GET":
        form.responsible_id.data = entry.user_id
        form.week_start.data = entry.week_start

    if form.validate_on_submit():
        if form.responsible_id.data not in [u.id for u in visible_users]:
            abort(403)

        entry.user_id = form.responsible_id.data
        entry.week_start = monday_of(form.week_start.data)
        entry.planned_task_quarter = form.planned_task_quarter.data.strip()
        entry.planned_activities_week = form.planned_activities_week.data.strip()
        entry.accomplishment = (form.accomplishment.data or "").strip()
        entry.status = form.status.data
        entry.accomplishment_level = form.accomplishment_level.data or None
        entry.reason_underperformance = (form.reason_underperformance.data or "").strip()
        entry.way_forward = (form.way_forward.data or "").strip()
        entry.planned_next_week = (form.planned_next_week.data or "").strip()
        db.session.commit()
        flash("Weekly report entry updated.", "success")
        return redirect(url_for("reports.list_entries"))

    return render_template("reports/form.html", form=form, title="Edit Weekly Report Entry", entry=entry)


@reports_bp.route("/<int:entry_id>/delete", methods=["POST"])
@login_required
def delete_entry(entry_id):
    entry = db.session.get(WeeklyReportEntry, entry_id)
    if entry is None:
        abort(404)
    if not can_manage_entry(current_user, entry):
        abort(403)

    db.session.delete(entry)
    db.session.commit()
    flash("Weekly report entry deleted.", "info")
    return redirect(url_for("reports.list_entries"))
