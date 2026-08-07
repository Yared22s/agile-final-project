from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, SubmitField
from wtforms.validators import Optional


class ExportFilterForm(FlaskForm):
    start_date = DateField("Start Date (leave blank for all)", validators=[Optional()])
    end_date = DateField("End Date (leave blank for all)", validators=[Optional()])
    employee_id = SelectField("Employee", coerce=int, validators=[Optional()])
    team_id = SelectField("Team", coerce=int, validators=[Optional()])
