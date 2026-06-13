from flask import Blueprint, request, jsonify, session, render_template
from shop.models import db
from shop.models.cart import Cart
from shop.models.product import Product
from utils import role_required

cart_bp = Blueprint('cart', __name__, url_prefix='/cart')


@cart_bp.route('/view', methods=['GET'])
@role_required('user', 'manager')
def view_cart():
    user_id = session['user_id']
    items = Cart.query.filter_by(user_id=user_id).all()
    total = sum(item.product.price * item.quantity for item in items if item.product)
    return render_template('cart.html', items=items, total=total)


@cart_bp.route('/add/<int:product_id>', methods=['POST'])
@role_required('user', 'manager')
def add_to_cart(product_id):
    user_id = session['user_id']
    product = Product.query.get_or_404(product_id)

    if product.stock < 1:
        return jsonify({'error': 'Product out of stock'}), 400

    existing = Cart.query.filter_by(user_id=user_id, product_id=product_id).first()
    if existing:
        existing.quantity += 1
    else:
        cart_item = Cart(user_id=user_id, product_id=product_id, quantity=1)
        db.session.add(cart_item)

    db.session.commit()
    return jsonify({'message': 'Product added to cart'})


@cart_bp.route('/data', methods=['GET'])
@role_required('user', 'manager')
def cart_data():
    user_id = session['user_id']
    items = Cart.query.filter_by(user_id=user_id).all()
    total = sum(item.product.price * item.quantity for item in items if item.product)
    return jsonify({
        'items': [item.to_dict() for item in items],
        'total': total
    })


@cart_bp.route('/update/<int:item_id>', methods=['PUT'])
@role_required('user', 'manager')
def update_cart(item_id):
    data = request.get_json()
    quantity = data.get('quantity', 1)

    cart_item = Cart.query.get_or_404(item_id)
    if cart_item.user_id != session['user_id'] and session.get('role') != 'manager':
        return jsonify({'error': 'Forbidden'}), 403

    if quantity <= 0:
        db.session.delete(cart_item)
    else:
        cart_item.quantity = quantity

    db.session.commit()
    return jsonify({'message': 'Cart updated'})


@cart_bp.route('/remove/<int:item_id>', methods=['DELETE'])
@role_required('user', 'manager')
def remove_from_cart(item_id):
    cart_item = Cart.query.get_or_404(item_id)
    if cart_item.user_id != session['user_id'] and session.get('role') != 'manager':
        return jsonify({'error': 'Forbidden'}), 403

    db.session.delete(cart_item)
    db.session.commit()
    return jsonify({'message': 'Item removed from cart'})
