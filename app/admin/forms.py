from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Optional

from app.models import ROLES


class UserForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    role = SelectField("Role", choices=[(r, r.capitalize()) for r in ROLES], validators=[DataRequired()])
    team_id = SelectField("Team", coerce=int, validators=[Optional()])
    password = PasswordField(
        "Password",
        validators=[Optional(), Length(min=6, message="Password must be at least 6 characters.")],
    )
    is_active_user = BooleanField("Active", default=True)
    submit = SubmitField("Save User")


class TeamForm(FlaskForm):
    name = StringField("Team Name", validators=[DataRequired(), Length(max=120)])
    manager_id = SelectField("Manager", coerce=int, validators=[Optional()])
    submit = SubmitField("Save Team")
