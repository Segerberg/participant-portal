"""
Flask application factory
"""
from flask import Flask, request, session
from flask_babel import Babel
from app.config import config
from app.extensions import db, migrate, login_manager, babel, csrf

"""
Flask application factory - Simplified version without Babel complexity
"""
from flask import Flask, request, session
from app.config import config
from app.extensions import db, migrate, login_manager, csrf

def create_app(config_name='development'):
    """Create Flask application"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize core extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Initialize Babel only if enabled
    USE_BABEL = app.config.get('USE_BABEL', False)
    if USE_BABEL:
        try:
            from app.extensions import babel
            if babel:
                babel.init_app(app)

                # Simple locale selector that works with most versions
                def get_locale():
                    if request.args.get('lang'):
                        session['lang'] = request.args.get('lang')
                    return session.get('lang', app.config.get('BABEL_DEFAULT_LOCALE', 'en'))

                # Try to set locale selector
                if hasattr(babel, 'localeselector'):
                    babel.localeselector(get_locale)
                elif hasattr(babel, 'locale_selector_func'):
                    babel.locale_selector_func = get_locale
        except Exception as e:
            print(f"Warning: Babel initialization failed: {e}")
            USE_BABEL = False

    # User loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        from app.auth.models import User
        return User.query.get(int(user_id))

    # Register blueprints
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.dummy import bp as dummy_bp
    app.register_blueprint(dummy_bp)

    # Register CLI commands
    from app.cli import register_cli_commands
    from app.dummy.cli import register_dummy_commands
    register_cli_commands(app)
    register_dummy_commands(app)

    # Register error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        from flask import render_template
        db.session.rollback()
        return render_template('errors/500.html'), 500

    # Context processors
    @app.context_processor
    def inject_conf_vars():
        return dict(
            LANGUAGES=app.config.get('LANGUAGES', ['en']),
            CURRENT_LANGUAGE=session.get('lang', app.config.get('BABEL_DEFAULT_LOCALE', 'en')),
            USE_BABEL=USE_BABEL
        )

    # Simple translation function fallback
    if not USE_BABEL:
        @app.template_global()
        def _(text):
            return text

        # Add to app context for Python code
        app.jinja_env.globals['_'] = lambda x: x

    return app