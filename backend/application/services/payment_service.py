# services/payment_service.py
from application.models import Payments, Reservations, ParkingLots
from application.extensions import db
from flask_security import current_user
from datetime import datetime, timezone
from sqlalchemy import and_
from sqlalchemy.orm import joinedload


def get_user_payment_history(filters):
    query = Payments.query.join(Reservations)\
        .filter(Reservations.user_id == current_user.id)\
        .options(
            joinedload(Payments.reservation).joinedload(Reservations.lot)
        )

    if filters.get("status"):
        query = query.filter(Payments.payment_status == filters.get("status"))

    if filters.get("method"):
        query = query.filter(Payments.payment_method == filters.get("method"))

    if filters.get("reservation_id"):
        query = query.filter(Payments.reservation_id == filters.get("reservation_id"))

    if filters.get("start_date") and filters.get("end_date"):
        try:
            start = datetime.strptime(filters.get("start_date"), "%Y-%m-%d").replace(tzinfo=timezone.utc)
            end = datetime.strptime(filters.get("end_date"), "%Y-%m-%d").replace(tzinfo=timezone.utc)
            query = query.filter(and_(Payments.payment_time >= start, Payments.payment_time <= end))
        except ValueError:
            pass

    payments = query.order_by(Payments.payment_time.desc()).all()
    result = [serialize_payment(p) for p in payments]
    return {"success": True, "payments": result}


def serialize_payment(payment):
    reservation = payment.reservation
    lot_name = reservation.lot.name if reservation and reservation.lot else "N/A"

    return {
        "id": payment.id,
        "reservation_id": payment.reservation_id,
        "lot": lot_name,
        "amount": payment.amount,
        "payment_method": payment.payment_method,
        "payment_status": payment.payment_status,
        "payment_time": payment.payment_time.strftime("%Y-%m-%d %H:%M"),
        "transaction_id": payment.transaction_id
    }
