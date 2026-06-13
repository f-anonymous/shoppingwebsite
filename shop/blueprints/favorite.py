from flask import Blueprint, jsonify, session, render_template
from shop.models import db
from shop.models.favorite import Favorite
from shop.models.product import Product
from utils import role_required

favorite_bp = Blueprint('favorite', __name__, url_prefix='/favorites')


@favorite_bp.route('/view', methods=['GET'])
@role_required('user', 'manager')
def view_favorites():
    user_id = session['user_id']
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    return render_template('favorites.html', favorites=favorites)


@favorite_bp.route('/add/<int:product_id>', methods=['POST'])
@role_required('user', 'manager')
def add_favorite(product_id):
    user_id = session['user_id']
    Product.query.get_or_404(product_id)

    existing = Favorite.query.filter_by(user_id=user_id, product_id=product_id).first()
    if existing:
        return jsonify({'message': 'Already in favorites'})

    fav = Favorite(user_id=user_id, product_id=product_id)
    db.session.add(fav)
    db.session.commit()
    return jsonify({'message': 'Added to favorites'}), 201


@favorite_bp.route('/remove/<int:product_id>', methods=['DELETE'])
@role_required('user', 'manager')
def remove_favorite(product_id):
    user_id = session['user_id']
    fav = Favorite.query.filter_by(user_id=user_id, product_id=product_id).first_or_404()
    db.session.delete(fav)
    db.session.commit()
    return jsonify({'message': 'Removed from favorites'})


@favorite_bp.route('/data', methods=['GET'])
@role_required('user', 'manager')
def favorites_data():
    user_id = session['user_id']
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    return jsonify({'favorites': [f.to_dict() for f in favorites]})
