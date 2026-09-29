from application.models import Subscriptions, ParkingLots, Payments
from application.extensions import db
from flask_security import current_user
from datetime import datetime, timedelta, timezone
import uuid

def get_user_subscriptions():
    subs = Subscriptions.query.filter_by(user_id=current_user.id).order_by(Subscriptions.start_date.desc()).all()
    return {"success": True, "subscriptions": [serialize_subscription(s) for s in subs]}

def create_user_subscription(data):
    lot_id = data.get("lot_id")
    sub_type = data.get("subscription_type")

    if not lot_id or sub_type not in ["monthly", "yearly"]:
        return {"success": False, "message": "Invalid input"}, 400

    lot = ParkingLots.query.get(lot_id)
    if not lot:
        return {"success": False, "message": "Parking lot not found"}, 404

    fee = lot.pricing_rate * (30 if sub_type == "monthly" else 365)

    start = datetime.now(timezone.utc)
    end = start + timedelta(days=30 if sub_type == "monthly" else 365)

    subscription = Subscriptions(
        user_id=current_user.id,
        lot_id=lot_id,
        subscription_type=sub_type,
        subscription_fee=fee,
        start_date=start,
        end_date=end,
        status="active"
    )

    db.session.add(subscription)
    db.session.flush()

    payment = Payments(
        reservation_id=None,
        subscription_id=subscription.id,
        amount=fee,
        payment_method="dummy_gateway",
        payment_time=datetime.now(timezone.utc),
        payment_status="completed",
        transaction_id=f"txn_{uuid.uuid4().hex[:10]}"
    )

    db.session.add(payment)
    db.session.commit()

    return {"success": True, "message": "Subscription created.", "subscription": serialize_subscription(subscription)}

def cancel_user_subscription(subscription_id):
    sub = Subscriptions.query.filter_by(id=subscription_id, user_id=current_user.id).first()
    if not sub:
        return {"success": False, "message": "Subscription not found"}, 404

    if sub.status != "active":
        return {"success": False, "message": "Only active subscriptions can be cancelled."}, 400

    sub.status = "cancelled"
    db.session.commit()
    return {"success": True, "message": "Subscription cancelled."}

def get_all_subscriptions():
    subs = Subscriptions.query.order_by(Subscriptions.start_date.desc()).all()
    return {"success": True, "subscriptions": [serialize_subscription(s) for s in subs]}

def get_subscriptions_by_lot(lot_id):
    subs = Subscriptions.query.filter_by(lot_id=lot_id).order_by(Subscriptions.start_date.desc()).all()
    return {"success": True, "subscriptions": [serialize_subscription(s) for s in subs]}

def serialize_subscription(sub):
    return {
        "id": sub.id,
        "user_id": sub.user_id,
        "lot_id": sub.lot_id,
        "lot_name": sub.lot_info.name if sub.lot_info else "Unknown",
        "type": sub.subscription_type,
        "fee": sub.subscription_fee,
        "start_date": sub.start_date.isoformat(),
        "end_date": sub.end_date.isoformat(),
        "status": sub.status
    }
