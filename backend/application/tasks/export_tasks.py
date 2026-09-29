from application.extensions import get_celery
import os
from datetime import datetime, timezone

celery = get_celery()

@celery.task(name='export_user_parking_data', ignore_result=True)
def export_user_parking_data(user_id):
    from app import create_app
    app = create_app()
    with app.app_context():
        from application.models import Users, Reservations, ExportLogs
        from application.extensions import db
        from application.utils.csv_utils import generate_parking_csv
        from application.services.notification_service import create_notification
        user = db.session.get(Users, user_id)
        if not user:
            return
        reservations = Reservations.query.filter_by(user_id=user_id)\
            .order_by(Reservations.start_time.desc()).all()
        if not reservations:
            create_notification(user_id, "No data available to export.", "info")
            return
        file_path = generate_parking_csv(reservations, user_id)
        log = ExportLogs(
            user_id=user_id, export_type="CSV",
            export_time=datetime.now(timezone.utc),
            status="completed", file_url=file_path
        )
        db.session.add(log)
        db.session.commit()
        create_notification(user_id,
            f"Export ready: {os.path.basename(file_path)}", "info")