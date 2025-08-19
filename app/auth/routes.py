from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from flask_babel import gettext as _
from app.auth import bp
from app.auth.forms import LoginForm
from app.auth.utils import get_auth_provider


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


@bp.route('/profile')
@login_required
def profile():
    """User profile route"""
    return render_template('auth/profile.html')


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