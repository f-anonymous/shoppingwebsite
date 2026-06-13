from functools import wraps
from flask import session, jsonify, redirect, url_for, request
from shop.models.user import User


def get_current_user():
    user_id = session.get('user_id')
    if user_id:
        return User.query.get(user_id)
    return None


def is_api_request():
    return request.is_json or request.path.endswith('/data')


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                if is_api_request():
                    return jsonify({'error': 'Unauthorized'}), 401
                return redirect(url_for('auth.login_page'))
            user_role = session.get('role')
            if user_role not in roles:
                if is_api_request():
                    return jsonify({'error': 'Forbidden'}), 403
                return redirect(url_for('main.home'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator
