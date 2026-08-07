from datetime import date, datetime, timedelta

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db

ROLE_ADMIN = "admin"
ROLE_MANAGER = "manager"
ROLE_EMPLOYEE = "employee"
ROLES = [ROLE_ADMIN, ROLE_MANAGER, ROLE_EMPLOYEE]

STATUS_CHOICES = [
    ("not_started", "Not Started"),
    ("in_progress", "In Progress"),
    ("completed", "Completed"),
    ("delayed", "Delayed"),
]

ACCOMPLISHMENT_LEVEL_CHOICES = [
    ("fully_accomplished", "Fully Accomplished"),
    ("partially_accomplished", "Partially Accomplished"),
    ("not_accomplished", "Not Accomplished"),
]


def monday_of(d: date) -> date:
    """Return the Monday (week start) of the week containing d."""
    return d - timedelta(days=d.weekday())


class Team(db.Model):
    __tablename__ = "teams"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    manager_id = db.Column(
        db.Integer, db.ForeignKey("users.id", use_alter=True, name="fk_teams_manager_id"), nullable=True
    )

    manager = db.relationship(
        "User", foreign_keys=[manager_id], post_update=True, backref="managed_teams"
    )
    members = db.relationship(
        "User", foreign_keys="User.team_id", back_populates="team"
    )

    def __repr__(self):
        return f"<Team {self.name}>"


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default=ROLE_EMPLOYEE)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=True)
    is_active_user = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    team = db.relationship(Team, foreign_keys=[team_id], back_populates="members")
    entries = db.relationship(
        "WeeklyReportEntry", back_populates="user", cascade="all, delete-orphan"
    )

    # Flask-Login uses this to gate login for deactivated accounts.
    @property
    def is_active(self):
        return self.is_active_user

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == ROLE_ADMIN

    @property
    def is_manager(self):
        return self.role == ROLE_MANAGER

    @property
    def is_employee(self):
        return self.role == ROLE_EMPLOYEE

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class WeeklyReportEntry(db.Model):
    __tablename__ = "weekly_report_entries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    week_start = db.Column(db.Date, nullable=False, index=True)

    planned_task_quarter = db.Column(db.Text, nullable=False)
    planned_activities_week = db.Column(db.Text, nullable=False)
    accomplishment = db.Column(db.Text, nullable=True, default="")
    status = db.Column(db.String(20), nullable=False, default="not_started")
    accomplishment_level = db.Column(db.String(30), nullable=True)
    reason_underperformance = db.Column(db.Text, nullable=True, default="")
    way_forward = db.Column(db.Text, nullable=True, default="")
    planned_next_week = db.Column(db.Text, nullable=True, default="")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship("User", back_populates="entries")

    @property
    def week_end(self) -> date:
        return self.week_start + timedelta(days=6)

    @property
    def status_label(self) -> str:
        return dict(STATUS_CHOICES).get(self.status, self.status)

    @property
    def accomplishment_level_label(self) -> str:
        return dict(ACCOMPLISHMENT_LEVEL_CHOICES).get(
            self.accomplishment_level, self.accomplishment_level or ""
        )

    def __repr__(self):
        return f"<WeeklyReportEntry {self.id} user={self.user_id} week={self.week_start}>"
