# services/admin_service.py
from application.models import Users, UserProfile, ActivityLogs
from application.extensions import db
from flask_security import current_user
from sqlalchemy import or_, and_
from datetime import datetime
from datetime import timezone
from sqlalchemy.orm import joinedload


def get_all_users(filters):
    page = int(filters.pop("page", 1))
    per_page = int(filters.pop("per_page", 20))
    query = Users.query

    if filters.get("active"):
        query = query.filter_by(active=filters.get("active") == "true")

    if filters.get("search"):
        term = f"%{filters.get('search')}%"
        query = query.filter(or_(Users.email.ilike(term), Users.username.ilike(term)))

    users = query.order_by(Users.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False).items
    result = [serialize_user(user, detail=True) for user in users]
    return {"success": True, "users": result}


def get_user_detail(user_id):
    user = db.session.get(Users, user_id).options(joinedload(Users.profile))
    if not user:
        return {"success": False, "message": "User not found"}, 404
    return {"success": True, "user": serialize_user(user, detail=True)}
    


def update_user_status(user_id, data):
    user = db.session.get(Users, user_id)
    if not user:
        return {"success": False, "message": "User not found"}, 404

    status = data.get("active")
    if status is None:
        return {"success": False, "message": "Missing 'active' in body"}, 400

    user.active = bool(status)
    db.session.commit()

    action = "reactivate" if user.active else "deactivate"
    log = ActivityLogs(
        user_id=current_user.id,  # Admin performing the action
        action_type=action,
        summary=f"{action.title()}d user account",
        target_table="users",
        target_id=user_id
    )
    db.session.add(log)
    db.session.commit()

    return {"success": True, "message": f"User {action}d successfully."}


def get_activity_logs(filters):
    page = int(filters.pop("page", 1))
    per_page = int(filters.pop("per_page", 20))
    query = ActivityLogs.query

    if filters.get("user_id"):
        query = query.filter_by(user_id=filters.get("user_id"))

    if filters.get("action_type"):
        query = query.filter_by(action_type=filters.get("action_type"))

    if filters.get("table"):
        query = query.filter_by(target_table=filters.get("table"))

    if filters.get("start_date") and filters.get("end_date"):
        try:
            start = datetime.strptime(filters.get("start_date"), "%Y-%m-%d").replace(tzinfo=timezone.utc)
            end = datetime.strptime(filters.get("end_date"), "%Y-%m-%d").replace(tzinfo=timezone.utc)
            query = query.filter(and_(ActivityLogs.timestamp >= start, ActivityLogs.timestamp <= end))
        except ValueError:
            pass

    logs = query.order_by(ActivityLogs.timestamp.desc()).paginate(page=page, per_page=per_page, error_out=False).items
    result = [serialize_log(log) for log in logs]
    return {"success": True, "logs": result}


def serialize_user(user, detail=False):
    data = {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "active": user.active,
        "created_at": user.created_at.strftime("%Y-%m-%d"),
        "roles": [r.name for r in user.roles]
    }
    if detail and user.profile:
        data["profile"] = {
            "full_name": user.profile.full_name,
            "gender": user.profile.gender,
            "phone_number": user.profile.phone_number,
            "city": user.profile.city,
            "state": user.profile.state,
            "country": user.profile.country
        }
    return data


def serialize_log(log):
    return {
        "id": log.id,
        "user_id": log.user_id,
        "action_type": log.action_type,
        "summary": log.summary,
        "table": log.target_table,
        "target_id": log.target_id,
        "timestamp": log.timestamp.strftime("%Y-%m-%d %H:%M")
    }
