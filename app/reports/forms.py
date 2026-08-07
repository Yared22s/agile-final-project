from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Optional

from app.models import ACCOMPLISHMENT_LEVEL_CHOICES, STATUS_CHOICES


class ReportEntryForm(FlaskForm):
    responsible_id = SelectField("Responsible", coerce=int, validators=[DataRequired()])
    week_start = DateField("Week Of (any day in the week)", validators=[DataRequired()])
    planned_task_quarter = TextAreaField("Planned Task for the Quarter", validators=[DataRequired()])
    planned_activities_week = TextAreaField("Planned Activities for the Week", validators=[DataRequired()])
    accomplishment = TextAreaField("Accomplishment", validators=[Optional()])
    status = SelectField("Status", choices=STATUS_CHOICES, validators=[DataRequired()])
    accomplishment_level = SelectField(
        "Accomplishment Level",
        choices=[("", "-- Select --")] + ACCOMPLISHMENT_LEVEL_CHOICES,
        validators=[Optional()],
    )
    reason_underperformance = TextAreaField("Reason for Underperformance", validators=[Optional()])
    way_forward = TextAreaField("Way Forward", validators=[Optional()])
    planned_next_week = TextAreaField("Planned for Next Week", validators=[Optional()])
    submit = SubmitField("Save Entry")


class ReportFilterForm(FlaskForm):
    class Meta:
        csrf = False

    employee_id = SelectField("Employee", coerce=int, validators=[Optional()])
    team_id = SelectField("Team", coerce=int, validators=[Optional()])
    week_start = DateField("Week Of", validators=[Optional()])
    submit = SubmitField("Filter")
