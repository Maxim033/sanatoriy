import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'sanatorium.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "your_very_long_and_secure_secret_key_here_12345")

    # Настройки безопасности
    WTF_CSRF_ENABLED = True
    WTF_CSRF_SECRET_KEY = os.environ.get("CSRF_SECRET_KEY", "csrf_secret_key_12345")

    # Лимиты для защиты от DoS
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size