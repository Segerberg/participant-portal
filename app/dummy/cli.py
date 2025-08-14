"""
Dummy app CLI commands
"""
import click
from flask import current_app
from flask.cli import with_appcontext

def register_dummy_commands(app):
    """Register dummy CLI commands"""

    @app.cli.group()
    def dummy():
        """Dummy app commands"""
        pass

    @dummy.command()
    @click.argument('count', default=10, type=int)
    @with_appcontext
    def seed_items(count):
        """Create sample items"""
        from app.dummy.models import Item

        for i in range(1, count + 1):
            item = Item(
                name=f'Sample Item {i}',
                description=f'This is a sample item number {i} for testing purposes.',
                is_active=True
            )
            item.save()
            click.echo(f'Created item: {item.name}')

        click.echo(f'Created {count} sample items!')

    @dummy.command()
    @with_appcontext
    def clear_items():
        """Clear all items"""
        from app.dummy.models import Item
        from app.extensions import db

        count = Item.query.count()
        Item.query.delete()
        db.session.commit()
        click.echo(f'Deleted {count} items!')

    @dummy.command()
    @with_appcontext
    def count_items():
        """Count items"""
        from app.dummy.models import Item

        total = Item.query.count()
        active = Item.query.filter_by(is_active=True).count()
        inactive = total - active

        click.echo(f'Total items: {total}')
        click.echo(f'Active items: {active}')
        click.echo(f'Inactive items: {inactive}')