from flask import Blueprint, request, jsonify, session, render_template
from shop.models import db
from shop.models.order import Order
from shop.models.order_item import OrderItem
from shop.models.cart import Cart
from shop.models.product import Product
from utils import role_required

order_bp = Blueprint('order', __name__, url_prefix='/orders')


@order_bp.route('/history', methods=['GET'])
@role_required('user', 'manager')
def order_history():
    user_id = session['user_id']
    orders = Order.query.filter_by(user_id=user_id).order_by(Order.order_date.desc()).all()
    return render_template('orders.html', orders=orders)


@order_bp.route('/place', methods=['POST'])
@role_required('user', 'manager')
def place_order():
    user_id = session['user_id']
    cart_items = Cart.query.filter_by(user_id=user_id).all()

    if not cart_items:
        return jsonify({'error': 'Cart is empty'}), 400

    total = 0
    for item in cart_items:
        product = item.product
        if product.stock < item.quantity:
            return jsonify({'error': f'Not enough stock for {product.name}'}), 400
        total += product.price * item.quantity

    order = Order(user_id=user_id, total=total, status='pending')
    db.session.add(order)
    db.session.flush()

    for item in cart_items:
        product = item.product
        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item.quantity,
            price=product.price
        )
        product.stock -= item.quantity
        db.session.add(order_item)
        db.session.delete(item)

    db.session.commit()
    return jsonify({'message': 'Order placed successfully', 'order': order.to_dict()}), 201


@order_bp.route('/data', methods=['GET'])
@role_required('user', 'manager')
def order_data():
    user_id = session['user_id']
    orders = Order.query.filter_by(user_id=user_id).order_by(Order.order_date.desc()).all()
    return jsonify({'orders': [o.to_dict() for o in orders]})


@order_bp.route('/<int:order_id>', methods=['GET'])
@role_required('user', 'manager')
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != session['user_id'] and session.get('role') not in ('admin', 'manager'):
        return jsonify({'error': 'Forbidden'}), 403
    return jsonify({'order': order.to_dict()})
