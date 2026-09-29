# services/feedback_service.py
from warnings import filters

from warnings import filters

from application.models import Feedbacks, Users, ParkingLots
from application.extensions import db
from sqlalchemy import and_
from datetime import datetime
from datetime import timezone

def submit_feedback(data, user_id):
    required = ["comments", "rating", "feedback_type"]
    if not all(k in data for k in required):
        return {"success": False, "message": "comments, rating, and feedback_type are required"}, 400

    if not (1 <= int(data["rating"]) <= 5):
        return {"success": False, "message": "Rating must be between 1 and 5"}, 400

    feedback = Feedbacks(
        user_id=user_id,
        lot_id=data.get("lot_id"),
        comments=data["comments"],
        rating=int(data["rating"]),
        feedback_type=data["feedback_type"],
        status="new"
    )
    db.session.add(feedback)
    db.session.commit()
    return {"success": True, "message": "Feedback submitted."}, 201

def get_user_feedbacks(user_id):
    page = int(filters.pop("page", 1))
    per_page = int(filters.pop("per_page", 20))
    feedbacks = db.session.query(Feedbacks).filter_by(user_id=user_id).order_by(Feedbacks.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False).items
    result = [serialize_feedback(fb) for fb in feedbacks]
    return {"success": True, "feedbacks": result}

def get_all_feedbacks(filters):
    page = int(filters.pop("page", 1))
    per_page = int(filters.pop("per_page", 20))
    query = db.session.query(Feedbacks)

    if filters.get("status"):
        query = query.filter_by(status=filters.get("status"))
    if filters.get("feedback_type"):
        query = query.filter_by(feedback_type=filters.get("feedback_type"))
    if filters.get("lot_id"):
        query = query.filter_by(lot_id=filters.get("lot_id"))
    if filters.get("user_id"):
        query = query.filter_by(user_id=filters.get("user_id"))
    if filters.get("start_date") and filters.get("end_date"):
        try:
            start = datetime.strptime(filters.get("start_date"), "%Y-%m-%d").replace(tzinfo=timezone.utc)
            end = datetime.strptime(filters.get("end_date"), "%Y-%m-%d").replace(tzinfo=timezone.utc)
            query = query.filter(and_(Feedbacks.created_at >= start, Feedbacks.created_at <= end))
        except ValueError:
            pass

    feedbacks = query.order_by(Feedbacks.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False).items
    result = [serialize_feedback(fb) for fb in feedbacks]
    return {"success": True, "feedbacks": result}

def get_feedback_detail(feedback_id):
    feedback = db.session.get(Feedbacks, feedback_id)
    if not feedback:
        return {"success": False, "message": "Feedback not found"}, 404
    return {"success": True, "feedback": serialize_feedback(feedback)}

def reply_to_feedback(feedback_id, data):
    feedback = db.session.get(Feedbacks, feedback_id)
    if not feedback:
        return {"success": False, "message": "Feedback not found"}, 404
    
    if feedback.feedback_type == "compliment":
        return {"success": False, "message": "Replies are not allowed for compliments."}, 400

    feedback.admin_reply = data.get("admin_reply")
    feedback.status = data.get("status", "resolved")
    db.session.commit()
    return {"success": True, "message": "Reply submitted."}

def serialize_feedback(fb):
    return {
        "id": fb.id,
        "user_id": fb.user_id,
        "lot_id": fb.lot_id,
        "comments": fb.comments,
        "rating": fb.rating,
        "feedback_type": fb.feedback_type,
        "status": fb.status,
        "admin_reply": fb.admin_reply,
        "created_at": fb.created_at.strftime("%Y-%m-%d %H:%M")
    }
