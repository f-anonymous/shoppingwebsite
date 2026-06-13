from flask import Blueprint, request, jsonify, render_template
from shop.models import db
from shop.models.product import Product
from shop.models.order import Order
from shop.models.user import User
from utils import role_required

manager_bp = Blueprint('manager', __name__, url_prefix='/manager')


def to_float(val, default=0):
    if val is None: return default
    return float(val)


def to_int(val, default=None):
    if val is None: return default
    return int(float(val))


@manager_bp.route('/dashboard', methods=['GET'])
@role_required('manager')
def dashboard():
    return render_template('manager_panel.html')

@manager_bp.route('/stats', methods=['GET'])
@role_required('manager')
def stats():
    return jsonify({
        'product_count': Product.query.count(),
        'order_count': Order.query.count(),
        'user_count': User.query.count()
    })


@manager_bp.route('/products', methods=['GET'])
@role_required('manager')
def list_products():
    products = Product.query.all()
    return jsonify({'products': [p.to_dict() for p in products]})


@manager_bp.route('/products/add', methods=['POST'])
@role_required('manager')
def add_product():
    data = request.get_json()
    if not data or 'name' not in data or 'price' not in data:
        return jsonify({'error': 'Name and price are required'}), 400

    product = Product(
        name=data['name'],
        description=data.get('description', ''),
        price=to_float(data['price']),
        stock=to_int(data.get('stock'), 0),
        image=data.get('image', ''),
        category_id=to_int(data.get('category_id')) or None
    )
    db.session.add(product)
    db.session.commit()
    return jsonify({'message': 'Product created', 'product': product.to_dict()}), 201


@manager_bp.route('/products/edit/<int:id>', methods=['PUT'])
@role_required('manager')
def edit_product(id):
    product = Product.query.get_or_404(id)
    data = request.get_json()

    if 'name' in data:
        product.name = data['name']
    if 'description' in data:
        product.description = data['description']
    if 'price' in data:
        product.price = to_float(data['price'])
    if 'stock' in data:
        product.stock = to_int(data['stock'])
    if 'image' in data:
        product.image = data['image']
    if 'category_id' in data:
        product.category_id = to_int(data['category_id']) or None

    db.session.commit()
    return jsonify({'message': 'Product updated', 'product': product.to_dict()})


@manager_bp.route('/products/delete/<int:id>', methods=['DELETE'])
@role_required('manager')
def delete_product(id):
    product = Product.query.get_or_404(id)
    from shop.models.cart import Cart
    from shop.models.favorite import Favorite
    from shop.models.order_item import OrderItem
    Cart.query.filter_by(product_id=id).delete()
    Favorite.query.filter_by(product_id=id).delete()
    OrderItem.query.filter_by(product_id=id).delete()
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted'})


@manager_bp.route('/orders', methods=['GET'])
@role_required('manager')
def list_orders():
    orders = Order.query.order_by(Order.order_date.desc()).all()
    return jsonify({'orders': [o.to_dict() for o in orders]})


@manager_bp.route('/orders/<int:id>/status', methods=['PUT'])
@role_required('manager')
def update_order_status(id):
    order = Order.query.get_or_404(id)
    data = request.get_json()
    if 'status' not in data:
        return jsonify({'error': 'Status is required'}), 400

    valid_statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']
    if data['status'] not in valid_statuses:
        return jsonify({'error': f'Invalid status. Must be one of: {valid_statuses}'}), 400

    order.status = data['status']
    db.session.commit()
    return jsonify({'message': 'Order status updated', 'order': order.to_dict()})


@manager_bp.route('/stock', methods=['GET'])
@role_required('manager')
def view_stock():
    products = Product.query.all()
    return jsonify({'stock': [{'id': p.id, 'name': p.name, 'stock': p.stock} for p in products]})


@manager_bp.route('/stock/<int:product_id>', methods=['PUT'])
@role_required('manager')
def update_stock(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    if 'stock' not in data:
        return jsonify({'error': 'Stock value is required'}), 400

    product.stock = int(data['stock'])
    db.session.commit()
    return jsonify({'message': 'Stock updated', 'product': {'id': product.id, 'name': product.name, 'stock': product.stock}})


@manager_bp.route('/users', methods=['GET'])
@role_required('manager')
def list_users():
    users = User.query.all()
    return jsonify({'users': [u.to_dict() for u in users]})


@manager_bp.route('/users/edit/<int:id>', methods=['PUT'])
@role_required('manager')
def edit_user(id):
    user = User.query.get_or_404(id)
    data = request.get_json()

    if 'role' in data:
        if data['role'] not in ('admin', 'manager', 'user'):
            return jsonify({'error': 'Invalid role'}), 400
        user.role = data['role']
    if 'full_name' in data:
        user.full_name = data['full_name']
    if 'email' in data:
        user.email = data['email']

    db.session.commit()
    return jsonify({'message': 'User updated', 'user': user.to_dict()})


@manager_bp.route('/users/delete/<int:id>', methods=['DELETE'])
@role_required('manager')
def delete_user(id):
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted'})
