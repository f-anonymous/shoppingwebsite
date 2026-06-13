from flask import Blueprint, request, jsonify, session, render_template
from shop.models import db
from shop.models.user import User
from utils import role_required, get_current_user

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')


@profile_bp.route('/view', methods=['GET'])
@role_required('user', 'manager', 'admin')
def view_profile():
    user = get_current_user()
    return render_template('profile.html', user=user)


@profile_bp.route('/edit', methods=['PUT'])
@role_required('user', 'manager', 'admin')
def edit_profile():
    user = get_current_user()
    data = request.get_json()

    if 'full_name' in data:
        user.full_name = data['full_name']
    if 'address' in data:
        user.address = data['address']
    if 'phone' in data:
        user.phone = data['phone']
    if 'email' in data:
        if User.query.filter(User.email == data['email'], User.id != user.id).first():
            return jsonify({'error': 'Email already in use'}), 400
        user.email = data['email']

    db.session.commit()
    return jsonify({'message': 'Profile updated', 'user': user.to_dict()})
