"""
Authentication forms
"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, Length
from flask_babel import lazy_gettext as _l
from app.auth.models import User

class LoginForm(FlaskForm):
    """Login form"""
    username = StringField(_l('Username'), validators=[DataRequired()])
    password = PasswordField(_l('Password'), validators=[DataRequired()])
    remember_me = BooleanField(_l('Remember Me'))
    submit = SubmitField(_l('Sign In'))

class RegistrationForm(FlaskForm):
    """Registration form - Admin only"""
    username = StringField(_l('Username'), validators=[
        DataRequired(),
        Length(min=4, max=20)
    ])
    email = StringField(_l('Email'), validators=[
        DataRequired(),
        Email()
    ])
    password = PasswordField(_l('Password'), validators=[
        DataRequired(),
        Length(min=6)
    ])
    password2 = PasswordField(_l('Repeat Password'), validators=[
        DataRequired(),
        EqualTo('password')
    ])
    is_admin = BooleanField(_l('Admin User'))
    submit = SubmitField(_l('Create User'))

    def validate_username(self, username):
        """Validate username uniqueness"""
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError(_l('Please use a different username.'))

    def validate_email(self, email):
        """Validate email uniqueness"""
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError(_l('Please use a different email address.'))

class ChangePasswordForm(FlaskForm):
    """Change password form"""
    current_password = PasswordField(_l('Current Password'), validators=[DataRequired()])
    new_password = PasswordField(_l('New Password'), validators=[
        DataRequired(),
        Length(min=6)
    ])
    new_password2 = PasswordField(_l('Repeat New Password'), validators=[
        DataRequired(),
        EqualTo('new_password')
    ])
    submit = SubmitField(_l('Change Password'))