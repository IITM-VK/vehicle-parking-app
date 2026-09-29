from application.models import Notifications
from application.extensions import db
from datetime import datetime, timezone


def create_notification(user_id, message, notification_type="info"):
    note = Notifications(
        user_id=user_id,
        message=message,
        notification_type=notification_type,
        status="sent",
        created_at=datetime.now(timezone.utc)
    )
    db.session.add(note)
    db.session.commit()


def get_notifications_for_user(user_id):
    notes = Notifications.query.filter_by(user_id=user_id)\
        .order_by(Notifications.created_at.desc()).limit(50).all()  # add limit
    unread_count = Notifications.query.filter_by(user_id=user_id, is_read=False).count()
    data = [{
        "id": n.id, "message": n.message, "type": n.notification_type,
        "is_read": n.is_read, "created_at": n.created_at.strftime('%Y-%m-%d %H:%M')
    } for n in notes]
    return {"success": True, "notifications": data, "unread": unread_count}, 200


def mark_notifications_read(user_id):
    Notifications.query.filter_by(user_id=user_id, is_read=False)\
        .update({"is_read": True})
    db.session.commit()
    return {"success": True, "message": "All notifications marked as read"}, 200
