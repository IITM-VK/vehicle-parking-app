from application.extensions import get_celery, db
from application.models import Users, Reservations, ExportLogs
from application.utils.csv_utils import generate_parking_csv
from application.services.notification_service import create_notification
from datetime import datetime, timezone
import os
from app import app

def register_export_tasks():
    celery = get_celery()

    @celery.task(name='export_user_parking_data')
    def export_user_parking_data(user_id):
        with app.app_context():
            user = Users.query.get(user_id)
            if not user:
                return

            reservations = Reservations.query.filter_by(user_id=user_id).order_by(Reservations.start_time.desc()).all()

            if not reservations:
                create_notification(user_id, "No parking history available to export.", notification_type="info")
                return

            file_path = generate_parking_csv(reservations, user_id)

            log = ExportLogs(
                user_id=user_id,
                export_type="CSV",
                export_time=datetime.utcnow().replace(tzinfo=timezone.utc),
                status="completed",
                file_url=file_path
            )
            db.session.add(log)
            db.session.commit()

            filename = os.path.basename(file_path)
            create_notification(
                user_id,
                message=f"Your parking history CSV ({filename}) is ready for download.",
                notification_type="info"
            )
