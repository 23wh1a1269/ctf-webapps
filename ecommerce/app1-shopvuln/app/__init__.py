from flask import Flask
from .db import init_db

def create_app():
    app = Flask(__name__)
    app.secret_key = "supersecretkey123"  # Vulnerability: hardcoded secret key

    app.secret_key = "supersecretkey123"  # Vulnerability: hardcoded secret key

    # Vulnerability: Session misconfiguration
    app.config['SESSION_COOKIE_HTTPONLY'] = False  # Allows JS to read session cookie
    app.config['SESSION_COOKIE_SECURE'] = False    # Cookie sent over HTTP
    app.config['PERMANENT_SESSION_LIFETIME'] = 86400 * 30  # 30 days - no expiry
    app.config['SESSION_COOKIE_SAMESITE'] = None   # No CSRF protection on cookie

    # Register blueprints
    from .routes.auth import auth_bp
    from .routes.products import products_bp
    from .routes.cart import cart_bp
    from .routes.profile import profile_bp
    from .routes.admin import admin_bp
    from .routes.download import download_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(download_bp)

    with app.app_context():
        init_db()

    return app