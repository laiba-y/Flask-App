# forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length, Email, Regexp, ValidationError

SQLI_BLACKLIST = [
    "select", "insert", "update", "delete", "drop", "truncate",
    "--", ";", "/*", "*/", "union", "or 1=1", "or '1'='1'"
]

def no_sql_keywords(form, field):
    # simple blacklist check (case-insensitive). Reject if contains suspicious token
    val = (field.data or "").lower()
    for kw in SQLI_BLACKLIST:
        if kw in val:
            raise ValidationError("Input contains disallowed characters or SQL keywords.")

class RecordForm(FlaskForm):
    fname = StringField(
        "First Name",
        validators=[
            DataRequired(),
            Length(min=1, max=80),
            Regexp(r"^[A-Za-z\s'-]+$", message="Names may only contain letters, spaces, hyphen and apostrophe."),
            no_sql_keywords
        ],
    )
    lname = StringField(
        "Last Name",
        validators=[
            DataRequired(),
            Length(min=1, max=80),
            Regexp(r"^[A-Za-z\s'-]+$", message="Names may only contain letters, spaces, hyphen and apostrophe."),
            no_sql_keywords
        ],
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Length(max=200), Email(message="Invalid email address."), no_sql_keywords],
    )
    submit = SubmitField("Submit")