"""
Authentication routes
"""
from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from flask_babel import gettext as _
from app.auth import bp
from app.auth.forms import LoginForm, RegistrationForm, ChangePasswordForm
from app.auth.models import User
from app.auth.utils import get_auth_provider
from app.extensions import db

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login route"""
    if current_user.is_authenticated:
        return redirect(url_for('dummy.index'))

    auth_provider = get_auth_provider()
    auth_type = current_app.config.get('AUTH_TYPE', 'local')

    if auth_type == 'openid':
        return render_template('auth/login.html',
                             auth_type=auth_type,
                             openid_url=auth_provider.get_login_url())

    form = LoginForm()
    if form.validate_on_submit():
        success, message = auth_provider.login(
            username=form.username.data,
            password=form.password.data,
            remember_me=form.remember_me.data
        )

        if success:
            flash(_(message), 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dummy.index'))
        else:
            flash(_(message), 'error')

    return render_template('auth/login.html', form=form, auth_type=auth_type)

@bp.route('/logout')
@login_required
def logout():
    """Logout route"""
    auth_provider = get_auth_provider()
    success, message = auth_provider.logout()

    if success:
        flash(_(message), 'success')

    return redirect(url_for('dummy.index'))

@bp.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    """Registration route - Admin only"""
    if not current_user.is_admin:
        flash(_('Access denied. Admin privileges required.'), 'error')
        return redirect(url_for('dummy.index'))

    # Only allow registration for local auth
    if current_app.config.get('AUTH_TYPE') != 'local':
        flash(_('Registration is not available with this authentication method.'), 'error')
        return redirect(url_for('auth.login'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            is_admin=form.is_admin.data
        )
        user.set_password(form.password.data)
        user.save()

        flash(_('User created successfully!'), 'success')
        return redirect(url_for('auth.register'))  # Stay on page to create more users

    return render_template('auth/register.html', form=form)

@bp.route('/profile')
@login_required
def profile():
    """User profile route"""
    return render_template('auth/profile.html')

@bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change password route"""
    # Only allow password change for local auth
    if current_app.config.get('AUTH_TYPE') != 'local':
        flash(_('Password change is not available with this authentication method.'), 'error')
        return redirect(url_for('auth.profile'))

    form = ChangePasswordForm()
    if form.validate_on_submit():
        if current_user.check_password(form.current_password.data):
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash(_('Password changed successfully!'), 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash(_('Current password is incorrect.'), 'error')

    return render_template('auth/change_password.html', form=form)

@bp.route('/openid/login')
def openid_login():
    """OpenID login route"""
    if current_app.config.get('AUTH_TYPE') != 'openid':
        flash(_('OpenID login is not enabled.'), 'error')
        return redirect(url_for('auth.login'))

    auth_provider = get_auth_provider()
    result = auth_provider.login()

    # Check if it's an error response (tuple) or redirect response
    if isinstance(result, tuple):
        success, message = result
        if not success:
            flash(_(message), 'error')
            return redirect(url_for('auth.login'))

    # If it's not a tuple, it should be a redirect response
    return result

@bp.route('/openid/callback')
def openid_callback():
    """OpenID callback route"""
    if current_app.config.get('AUTH_TYPE') != 'openid':
        flash(_('OpenID login is not enabled.'), 'error')
        return redirect(url_for('auth.login'))

    auth_provider = get_auth_provider()
    success, message = auth_provider.handle_callback()

    if success:
        flash(_(message), 'success')
        next_page = request.args.get('next')
        return redirect(next_page) if next_page else redirect(url_for('dummy.index'))
    else:
        flash(_(message), 'error')
        return redirect(url_for('auth.login'))