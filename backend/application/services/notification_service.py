from application.models import Notifications
from application.extensions import db
from datetime import datetime


def create_notification(user_id, message, notification_type="info"):
    note = Notifications(
        user_id=user_id,
        message=message,
        notification_type=notification_type,
        status="sent",
        created_at=datetime.utcnow()
    )
    db.session.add(note)
    db.session.commit()


def get_notifications_for_user(user_id):
    notes = Notifications.query.filter_by(user_id=user_id).order_by(Notifications.created_at.desc()).all()
    data = [{
        "id": n.id,
        "message": n.message,
        "type": n.notification_type,
        "status": n.status,
        "created_at": n.created_at.strftime('%Y-%m-%d %H:%M')
    } for n in notes]

    return {"success": True, "notifications": data}, 200