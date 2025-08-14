"""
Dummy app forms
"""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, BooleanField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Length
from flask_babel import lazy_gettext as _l

class ItemForm(FlaskForm):
    """Form for creating and editing items"""
    name = StringField(_l('Name'), validators=[
        DataRequired(),
        Length(min=1, max=100)
    ])
    description = TextAreaField(_l('Description'), validators=[
        Length(max=500)
    ])
    is_active = BooleanField(_l('Active'), default=True)
    submit = SubmitField(_l('Save'))

class SearchForm(FlaskForm):
    """Form for searching items"""
    query = StringField(_l('Search'), validators=[Length(max=100)])
    submit = SubmitField(_l('Search'))

class DeleteForm(FlaskForm):
    """Simple form for delete confirmation with CSRF protection"""
    submit = SubmitField(_l('Delete'))