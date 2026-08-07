import os
import tempfile

import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db as _db
from app.models import ROLE_ADMIN, ROLE_EMPLOYEE, ROLE_MANAGER, Team, User


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")

    class _Config(TestConfig):
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"

    application = create_app(_Config)

    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def db(app):
    return _db


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def users(db):
    admin = User(name="Admin", email="admin@test.com", role=ROLE_ADMIN)
    admin.set_password("pass1234")
    manager = User(name="Manager", email="manager@test.com", role=ROLE_MANAGER)
    manager.set_password("pass1234")
    db.session.add_all([admin, manager])
    db.session.flush()

    team = Team(name="Team A", manager_id=manager.id)
    db.session.add(team)
    db.session.flush()
    manager.team_id = team.id

    employee = User(
        name="Employee One", email="employee@test.com", role=ROLE_EMPLOYEE, team_id=team.id
    )
    employee.set_password("pass1234")

    other_employee = User(
        name="Outsider", email="other@test.com", role=ROLE_EMPLOYEE
    )
    other_employee.set_password("pass1234")

    db.session.add_all([employee, other_employee])
    db.session.commit()

    return {
        "admin": admin,
        "manager": manager,
        "employee": employee,
        "other_employee": other_employee,
        "team": team,
    }


def login(client, email, password="pass1234"):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )
