"""
Dummy app API endpoints
"""
from flask import jsonify, request
from flask_login import login_required
from app.dummy import bp
from app.dummy.models import Item
from app.extensions import db


@bp.route('/api/items', methods=['GET'])
def api_get_items():
    """Get all items via API"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '')

    query = Item.query

    if search:
        query = query.filter(Item.name.contains(search))

    items = query.order_by(Item.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        'items': [item.to_dict() for item in items.items],
        'total': items.total,
        'page': items.page,
        'per_page': items.per_page,
        'has_next': items.has_next,
        'has_prev': items.has_prev
    })


@bp.route('/api/items/<int:id>', methods=['GET'])
def api_get_item(id):
    """Get specific item via API"""
    item = Item.query.get_or_404(id)
    return jsonify(item.to_dict())


@bp.route('/api/items', methods=['POST'])
@login_required
def api_create_item():
    """Create new item via API"""
    data = request.get_json()

    if not data or 'name' not in data:
        return jsonify({'error': 'Name is required'}), 400

    item = Item(
        name=data['name'],
        description=data.get('description', ''),
        is_active=data.get('is_active', True)
    )
    item.save()

    return jsonify(item.to_dict()), 201


@bp.route('/api/items/<int:id>', methods=['PUT'])
@login_required
def api_update_item(id):
    """Update item via API"""
    item = Item.query.get_or_404(id)
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    if 'name' in data:
        item.name = data['name']
    if 'description' in data:
        item.description = data['description']
    if 'is_active' in data:
        item.is_active = data['is_active']

    db.session.commit()

    return jsonify(item.to_dict())


@bp.route('/api/items/<int:id>', methods=['DELETE'])
@login_required
def api_delete_item(id):
    """Delete item via API"""
    item = Item.query.get_or_404(id)
    item.delete()

    return jsonify({'message': 'Item deleted successfully'}), 200