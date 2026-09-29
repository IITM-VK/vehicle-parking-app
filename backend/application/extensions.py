from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_mail import Mail
import os
from celery import Celery
from celery.schedules import crontab


db = SQLAlchemy()
migrate = Migrate()
mail = Mail()

datastore = None
celery = None

def  make_celery(app):
    celery = Celery(
        app.import_name,
        broker=app.config["CELERY_BROKER_URL"],
    )
    celery.conf.update(app.config)
    celery.conf.beat_schedule = {
        "daily_user_reminder": {
            "task": "send_daily_reminders",
            "schedule": crontab(hour=18, minute=0),  # Every day at 6 PM
        },
        "monthly_user_report": {
            "task": "send_monthly_activity_report",
            "schedule": crontab(day_of_month=1, hour=8, minute=0),  # 1st of month at 8 AM
        },
        "auto_complete_reservations": {
            "task": "auto_complete_reservations",
            "schedule": crontab(minute='*/5'),  # Every 5 minutes
        },
    }
    celery.conf.timezone = "Asia/Kolkata"  # Adjust to your timezone if needed
    celery.conf.enable_utc = False
    return celery

def init_extensions(app):
    global celery
    celery = make_celery(app)

    db.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)

def get_celery():
    global celery
    if celery is None:
        raise RuntimeError("Celery has not been initialized. Call init_extensions(app) first.")
    return celery

