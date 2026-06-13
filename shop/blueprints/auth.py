from flask import Blueprint, request, jsonify, session, render_template
from shop.models import db
from shop.models.user import User
from shop.schemas.user_schema import register_schema, login_schema
from jsonschema import validate, ValidationError

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET'])
def login_page():
    return render_template('login.html')


@auth_bp.route('/register', methods=['GET'])
def register_page():
    return render_template('register.html')


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    try:
        validate(instance=data, schema=register_schema)
    except ValidationError as e:
        return jsonify({'error': str(e.message)}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400

    user = User(
        username=data['username'],
        email=data['email'],
        full_name=data.get('full_name', ''),
        address=data.get('address', ''),
        phone=data.get('phone', '')
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': 'User registered successfully', 'user': user.to_dict()}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    try:
        validate(instance=data, schema=login_schema)
    except ValidationError as e:
        return jsonify({'error': str(e.message)}), 400

    user = User.query.filter_by(username=data['username']).first()
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid username or password'}), 401

    session['user_id'] = user.id
    session['username'] = user.username
    session['role'] = user.role

    return jsonify({'message': 'Login successful', 'user': user.to_dict()})


@auth_bp.route('/logout', methods=['GET'])
def logout():
    session.clear()
    return render_template('login.html')
