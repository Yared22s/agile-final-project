from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.admin.forms import TeamForm, UserForm
from app.auth.decorators import roles_required
from app.extensions import db
from app.models import ROLE_ADMIN, Team, User

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _team_choices():
    choices = [(0, "-- No Team --")] + [(t.id, t.name) for t in Team.query.order_by(Team.name).all()]
    return choices


def _manager_choices():
    managers = User.query.filter(User.role.in_(["manager", "admin"])).order_by(User.name).all()
    return [(0, "-- No Manager --")] + [(m.id, m.name) for m in managers]


@admin_bp.route("/users")
@login_required
@roles_required(ROLE_ADMIN)
def list_users():
    users = User.query.order_by(User.name).all()
    return render_template("admin/users.html", users=users)


@admin_bp.route("/users/new", methods=["GET", "POST"])
@login_required
@roles_required(ROLE_ADMIN)
def new_user():
    form = UserForm()
    form.team_id.choices = _team_choices()
    if form.validate_on_submit():
        if not form.password.data:
            flash("Password is required for new users.", "danger")
            return render_template("admin/user_form.html", form=form, title="New User")
        if User.query.filter_by(email=form.email.data.lower().strip()).first():
            flash("A user with that email already exists.", "danger")
            return render_template("admin/user_form.html", form=form, title="New User")

        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            role=form.role.data,
            team_id=form.team_id.data or None,
            is_active_user=form.is_active_user.data,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f"User {user.name} created.", "success")
        return redirect(url_for("admin.list_users"))

    return render_template("admin/user_form.html", form=form, title="New User")


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@roles_required(ROLE_ADMIN)
def edit_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)

    form = UserForm(obj=user)
    form.team_id.choices = _team_choices()
    if not form.is_submitted():
        form.team_id.data = user.team_id or 0

    if form.validate_on_submit():
        existing = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if existing and existing.id != user.id:
            flash("A user with that email already exists.", "danger")
            return render_template("admin/user_form.html", form=form, title="Edit User", user=user)

        user.name = form.name.data.strip()
        user.email = form.email.data.lower().strip()
        user.role = form.role.data
        user.team_id = form.team_id.data or None
        user.is_active_user = form.is_active_user.data
        if form.password.data:
            user.set_password(form.password.data)
        db.session.commit()
        flash(f"User {user.name} updated.", "success")
        return redirect(url_for("admin.list_users"))

    return render_template("admin/user_form.html", form=form, title="Edit User", user=user)


@admin_bp.route("/teams")
@login_required
@roles_required(ROLE_ADMIN)
def list_teams():
    teams = Team.query.order_by(Team.name).all()
    return render_template("admin/teams.html", teams=teams)


@admin_bp.route("/teams/new", methods=["GET", "POST"])
@login_required
@roles_required(ROLE_ADMIN)
def new_team():
    form = TeamForm()
    form.manager_id.choices = _manager_choices()
    if form.validate_on_submit():
        team = Team(name=form.name.data.strip(), manager_id=form.manager_id.data or None)
        db.session.add(team)
        db.session.commit()
        flash(f"Team {team.name} created.", "success")
        return redirect(url_for("admin.list_teams"))
    return render_template("admin/team_form.html", form=form, title="New Team")


@admin_bp.route("/teams/<int:team_id>/edit", methods=["GET", "POST"])
@login_required
@roles_required(ROLE_ADMIN)
def edit_team(team_id):
    team = db.session.get(Team, team_id)
    if team is None:
        abort(404)

    form = TeamForm(obj=team)
    form.manager_id.choices = _manager_choices()
    if not form.is_submitted():
        form.manager_id.data = team.manager_id or 0

    if form.validate_on_submit():
        team.name = form.name.data.strip()
        team.manager_id = form.manager_id.data or None
        db.session.commit()
        flash(f"Team {team.name} updated.", "success")
        return redirect(url_for("admin.list_teams"))

    return render_template("admin/team_form.html", form=form, title="Edit Team", team=team)
