"""
CLI commands for the Flask application
"""
import click
from flask.cli import with_appcontext
from app.extensions import db

def register_cli_commands(app):
    """Register CLI commands with the Flask app"""

    @app.cli.command()
    @click.option('--drop', is_flag=True, help='Drop all tables before creating')
    @with_appcontext
    def init_db(drop):
        """Initialize the database"""
        if drop:
            click.echo('Dropping all tables...')
            db.drop_all()

        click.echo('Creating all tables...')
        db.create_all()
        click.echo('Database initialized!')

    @app.cli.command()
    @with_appcontext
    def seed_db():
        """Seed the database with sample data"""
        from app.auth.models import User
        from app.dummy.models import Item

        # Create sample users
        if not User.query.filter_by(email='admin@example.com').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                is_admin=True
            )
            admin.set_password('password')
            admin.save()
            click.echo('Created admin user: admin@example.com / password')

        if not User.query.filter_by(email='user@example.com').first():
            user = User(
                username='user',
                email='user@example.com'
            )
            user.set_password('password')
            user.save()
            click.echo('Created regular user: user@example.com / password')

        # Create sample items
        sample_items = [
            {'name': 'Sample Item 1', 'description': 'This is the first sample item'},
            {'name': 'Sample Item 2', 'description': 'This is the second sample item'},
            {'name': 'Sample Item 3', 'description': 'This is the third sample item'}
        ]

        for item_data in sample_items:
            if not Item.query.filter_by(name=item_data['name']).first():
                item = Item(**item_data)
                item.save()
                click.echo(f'Created item: {item.name}')

        click.echo('Database seeded successfully!')

    @app.cli.command()
    @with_appcontext
    def translate():
        """Update all language translations"""
        import os
        import subprocess

        # Extract translatable strings
        if os.system('pybabel extract -F babel.cfg -k _l -o messages.pot .'):
            raise RuntimeError('extract command failed')

        # Update existing translations
        if os.system('pybabel update -i messages.pot -d app/translations'):
            # If update fails, try to initialize
            click.echo('Update failed, trying to initialize translations...')
            if os.system('pybabel init -i messages.pot -d app/translations -l en'):
                raise RuntimeError('init command failed')

        # Clean up
        if os.path.exists('messages.pot'):
            os.remove('messages.pot')

        click.echo('Translations updated successfully!')

    @app.cli.command()
    @with_appcontext
    def init_translations():
        """Initialize translations for a new language"""
        import os

        # Extract first
        if os.system('pybabel extract -F babel.cfg -k _l -o messages.pot .'):
            raise RuntimeError('extract command failed')

        # Initialize English
        if os.system('pybabel init -i messages.pot -d app/translations -l en'):
            click.echo('English translations already exist or failed to create')

        # Clean up
        if os.path.exists('messages.pot'):
            os.remove('messages.pot')

        click.echo('Translation initialization completed!')

    @app.cli.command()
    @with_appcontext
    def compile_translations():
        """Compile all language translations"""
        import os

        if os.system('pybabel compile -d app/translations'):
            raise RuntimeError('compile command failed')

        click.echo('Translations compiled successfully!')