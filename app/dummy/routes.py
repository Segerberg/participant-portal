from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from flask_babel import gettext as _
from app.dummy import bp
from app.dummy.models import Item
from app.dummy.forms import ItemForm, SearchForm, DeleteForm
from app.extensions import db

@bp.route('/')
def index():
    search_form = SearchForm()
    page = request.args.get('page', 1, type=int)
    per_page = 10

    query = Item.query

    # Handle search
    search_query = request.args.get('query', '')
    if search_query:
        query = query.filter(Item.name.contains(search_query))

    items = query.order_by(Item.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('dummy/index.html',
                         items=items,
                         search_form=search_form,
                         search_query=search_query)

@bp.route('/items')
def items():
    search_form = SearchForm()
    delete_form = DeleteForm()  # CSRF
    page = request.args.get('page', 1, type=int)
    per_page = 10

    query = Item.query

    search_query = request.args.get('query', '')
    if search_query:
        query = query.filter(Item.name.contains(search_query))

    items = query.order_by(Item.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('dummy/items.html',
                         items=items,
                         search_form=search_form,
                         delete_form=delete_form,
                         search_query=search_query)

@bp.route('/items/create', methods=['GET', 'POST'])
@login_required
def create_item():
    form = ItemForm()
    if form.validate_on_submit():
        item = Item(
            name=form.name.data,
            description=form.description.data,
            is_active=form.is_active.data
        )
        item.save()
        flash(_('Item created successfully!'), 'success')
        return redirect(url_for('dummy.items'))

    return render_template('dummy/create_item.html', form=form)

@bp.route('/items/<int:id>')
def item_detail(id):
    item = Item.query.get_or_404(id)
    delete_form = DeleteForm()  # For CSRF protection
    return render_template('dummy/item_detail.html', item=item, delete_form=delete_form)

@bp.route('/items/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_item(id):
    item = Item.query.get_or_404(id)
    form = ItemForm(obj=item)

    if form.validate_on_submit():
        form.populate_obj(item)
        db.session.commit()
        flash(_('Item updated successfully!'), 'success')
        return redirect(url_for('dummy.item_detail', id=item.id))

    return render_template('dummy/edit_item.html', form=form, item=item)

@bp.route('/items/<int:id>/delete', methods=['POST'])
@login_required
def delete_item(id):
    form = DeleteForm()
    if form.validate_on_submit():
        item = Item.query.get_or_404(id)
        item.delete()
        flash(_('Item deleted successfully!'), 'success')
        return redirect(url_for('dummy.items'))
    else:
        flash(_('Invalid request.'), 'error')
        return redirect(url_for('dummy.items'))