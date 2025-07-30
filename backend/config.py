import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    """Base configuration shared across environments."""

    # Flask core
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev_secret_key")
    SECURITY_PASSWORD_SALT = os.environ.get("SECURITY_PASSWORD_SALT", "dev_salt")
    # JWT (if used separately from Flask-Security token auth)
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "fallback_jwt_secret")

    # SQLAlchemy
    SQLALCHEMY_TRACK_MODIFICATIONS = True

    # Flask-Security settings
    SECURITY_PASSWORD_HASH = 'bcrypt'
    SECURITY_TOKEN_AUTHENTICATION_HEADER = os.environ.get("SECURITY_TOKEN_AUTHENTICATION_HEADER", "Authentication-Token")
    SECURITY_TOKEN_AUTHENTICATION_KEY = os.environ.get("SECURITY_TOKEN_AUTHENTICATION_KEY", "auth_token")
    SECURITY_TOKEN_AUTHENTICATION_ENABLED = os.environ.get("SECURITY_TOKEN_AUTHENTICATION_ENABLED", "True").lower() == "true"
    SECURITY_TOKEN_MAX_AGE = int(os.environ.get("SECURITY_TOKEN_MAX_AGE", 3600))  # 1 hour

    SECURITY_REGISTERABLE = os.environ.get("SECURITY_REGISTERABLE", "True").lower() == "true"
    SECURITY_RECOVERABLE = os.environ.get("SECURITY_RECOVERABLE", "True").lower() == "true"
    SECURITY_CONFIRMABLE = os.environ.get("SECURITY_CONFIRMABLE", "False").lower() == "true"
    SECURITY_TRACKABLE = os.environ.get("SECURITY_TRACKABLE", "True").lower() == "true"
    SECURITY_CHANGEABLE = os.environ.get("SECURITY_CHANGEABLE", "True").lower() == "true"

    # Redis & Celery
    CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL")
    result_backend = os.environ.get("CELERY_RESULT_BACKEND")

    # Flask Mail settings (for reset emails, reports)
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "True").lower() == "true"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", MAIL_USERNAME)


class LocalDevelopmentConfig(Config):
    DEBUG = True
    ENV = "development"
    WTF_CSRF_ENABLED = False  # Disable CSRF for development
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath(os.path.join(basedir, 'instance', 'parking_dev.db'))}"


class ProductionConfig(Config):
    DEBUG = False
    ENV = "production"
    WTF_CSRF_ENABLED = True  # Enable CSRF for production
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.abspath(os.path.join(basedir, 'instance', 'parking_prod.db'))}")
