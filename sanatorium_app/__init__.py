from flask import Flask
from flask_wtf.csrf import CSRFProtect
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)
    app.config.from_object('sanatorium_app.config.Config')

    # Инициализация расширений
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)  # Включение CSRF защиты

    # Регистрация Blueprint
    from .routes import bp as main_bp
    app.register_blueprint(main_bp)

    # HTTP заголовки безопасности
    @app.after_request
    def set_security_headers(response):
        # Content Security Policy
        response.headers[
            'Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net;"
        # XSS Protection
        response.headers['X-XSS-Protection'] = '1; mode=block'
        # MIME-type sniffing protection
        response.headers['X-Content-Type-Options'] = 'nosniff'
        # Clickjacking protection
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        # HSTS
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'

        return response

    return app