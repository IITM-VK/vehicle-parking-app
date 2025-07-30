from flask import Flask
from application.extensions import db, init_extensions
from application.models import Users, Roles
from config import LocalDevelopmentConfig, ProductionConfig
from application.routes import register_routes
from flask_security import Security, SQLAlchemyUserDatastore, hash_password
import os
import sys
from flask_cors import CORS
from alembic.config import Config as AlembicConfig
from alembic import command
from sqlalchemy import inspect

from dotenv import load_dotenv
load_dotenv()


def create_app():
    app = Flask(__name__)

    # Choose config
    if os.getenv("FLASK_ENV") == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(LocalDevelopmentConfig)

    # Initialize CORS
    CORS(app, resources={r"/api/*": {"origins": "http://localhost:8080"}}, supports_credentials=True)

    # Initialize core extensions
    init_extensions(app)
    
    # Initialize datastore for Flask-Security
    from application import extensions
    from application.models import Users, Roles
    extensions.datastore = SQLAlchemyUserDatastore(db, Users, Roles)
    app.security = Security(app, extensions.datastore)

    with app.app_context():
        if not is_cli_command():
            handle_database_setup()
            if table_exists("roles"):
                seed_data()
            else:
                print("[INFO] Skipping seed_data: 'roles' table not found.")
        else:
            print("[INFO] CLI command detected — skipping setup/seeding.")

    # Initialize API Routes
    register_routes(app)

    return app

def handle_database_setup():
    # Run Alembic migrations in production automatically.
    env = os.getenv("FLASK_ENV", "development")
    if env == "production":
        try:
            print("[INFO] Running Alembic migrations...")
            alembic_cfg = AlembicConfig(os.path.join(os.path.dirname(__file__), "migrations/alembic.ini"))
            command.upgrade(alembic_cfg, "head")
        except Exception as e:
            print(f"[ERROR] Migration failed: {e}")

def seed_data():
    # Seed default roles and users if they don't exist.
    from application.extensions import datastore


    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")
    user_email = os.getenv("DEFAULT_USER_EMAIL")
    user_password = os.getenv("DEFAULT_USER_PASSWORD")

    if not datastore.find_role("admin"):
        datastore.create_role(name='admin', description='Administrator')
    if not datastore.find_role("user"):
        datastore.create_role(name='user', description='Regular User')
    db.session.commit()

    if not datastore.find_user(email=admin_email):
        datastore.create_user(
            email=admin_email,
            username="admin",
            password=hash_password(admin_password),
            roles=['admin']
        )

    if not datastore.find_user(email=user_email):
        datastore.create_user(
            email=user_email,
            username="Vivek",
            password=hash_password(user_password),
            roles=['user']
        )
    db.session.commit()

def table_exists(table_name):
    """Check if a table exists in the database."""
    inspector = inspect(db.engine)
    return table_name in inspector.get_table_names()

def is_cli_command():
    """Detect if Flask is running a CLI command like db init/migrate."""
    return any(arg in sys.argv for arg in ["db", "shell", "migrate", "upgrade", "init"])


# App instance
app = create_app()

# Main
if __name__ == "__main__":
    app.run()
