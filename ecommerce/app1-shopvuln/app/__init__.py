from flask import Flask
from .db import init_db

def create_app():
    app = Flask(__name__)
    app.secret_key = "supersecretkey123"

    from .routes.auth import auth_bp
    from .routes.products import products_bp
    from .routes.cart import cart_bp
    from .routes.profile import profile_bp
    from .routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(admin_bp)

    with app.app_context():
        init_db()

    return app