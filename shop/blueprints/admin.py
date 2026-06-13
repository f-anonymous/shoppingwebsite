from flask import Blueprint, request, jsonify, render_template, session
from shop.models import db
from shop.models.product import Product
from shop.models.category import Category
from shop.models.user import User
from shop.models.order import Order
from shop.schemas.product_schema import create_product_schema, update_product_schema
from utils import role_required
from jsonschema import validate, ValidationError

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def to_float(val, default=0):
    if val is None: return default
    return float(val)


def to_int(val, default=None):
    if val is None: return default
    return int(float(val))


@admin_bp.route('/dashboard', methods=['GET'])
@role_required('admin', 'manager')
def dashboard():
    if session.get('role') == 'admin':
        return render_template('admin_panel.html')
    return render_template('manager_panel.html')


@admin_bp.route('/stats', methods=['GET'])
@role_required('admin', 'manager')
def stats():
    return jsonify({
        'product_count': Product.query.count(),
        'user_count': User.query.count(),
        'order_count': Order.query.count(),
        'categories': [c.to_dict() for c in Category.query.all()]
    })


@admin_bp.route('/products', methods=['GET'])
@role_required('admin', 'manager')
def list_products():
    products = Product.query.all()
    return jsonify({'products': [p.to_dict() for p in products]})


@admin_bp.route('/products', methods=['POST'])
@role_required('admin', 'manager')
def create_product():
    data = request.get_json()
    try:
        validate(instance=data, schema=create_product_schema)
    except ValidationError as e:
        return jsonify({'error': str(e.message)}), 400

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


@admin_bp.route('/products/edit/<int:id>', methods=['PUT'])
@role_required('admin', 'manager')
def edit_product(id):
    product = Product.query.get_or_404(id)
    data = request.get_json()
    try:
        validate(instance=data, schema=update_product_schema)
    except ValidationError as e:
        return jsonify({'error': str(e.message)}), 400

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


@admin_bp.route('/products/delete/<int:id>', methods=['DELETE'])
@role_required('admin', 'manager')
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


@admin_bp.route('/users', methods=['GET'])
@role_required('admin', 'manager')
def list_users():
    users = User.query.all()
    return jsonify({'users': [u.to_dict() for u in users]})


@admin_bp.route('/users/edit/<int:id>', methods=['PUT'])
@role_required('admin', 'manager')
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


@admin_bp.route('/users/delete/<int:id>', methods=['DELETE'])
@role_required('admin', 'manager')
def delete_user(id):
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted'})


@admin_bp.route('/categories', methods=['GET'])
@role_required('admin', 'manager')
def list_categories():
    categories = Category.query.all()
    return jsonify({'categories': [c.to_dict() for c in categories]})


@admin_bp.route('/categories', methods=['POST'])
@role_required('admin', 'manager')
def create_category():
    data = request.get_json()
    if not data or 'name' not in data:
        return jsonify({'error': 'Category name is required'}), 400

    category = Category(name=data['name'], description=data.get('description', ''))
    db.session.add(category)
    db.session.commit()
    return jsonify({'message': 'Category created', 'category': category.to_dict()}), 201
