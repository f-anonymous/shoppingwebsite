from flask import Flask
from config import DevelopmentConfig
from shop.models import db
from flask_migrate import Migrate


def create_app():
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    db.init_app(app)
    Migrate(app, db)
    from shop.blueprints.main import main_bp
    from shop.blueprints.auth import auth_bp
    from shop.blueprints.cart import cart_bp
    from shop.blueprints.order import order_bp
    from shop.blueprints.favorite import favorite_bp
    from shop.blueprints.admin import admin_bp
    from shop.blueprints.manager import manager_bp
    from shop.blueprints.profile import profile_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(favorite_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(manager_bp)
    app.register_blueprint(profile_bp)

    @app.after_request
    def no_cache(response):
        if response.content_type and 'text/html' in response.content_type:
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
        return response

    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
