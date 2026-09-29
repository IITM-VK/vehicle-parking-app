# dashboard_service.py
from unittest import case

from application.extensions import db
from application.models import Users, Reservations, Payments, Subscriptions, ParkingLots, ParkingSpots, Vehicles
from sqlalchemy import func
from datetime import datetime, timedelta, timezone
import json
from application.utils.cache import cache_get, cache_set


# ------------------ ADMIN DASHBOARD SUMMARY ------------------ #
def get_admin_dashboard_data():
    cached = cache_get("admin_dashboard")
    if cached:
        return {"success": True, "data": json.loads(cached)}, 200

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)

    total_users = Users.query.count()
    total_lots = ParkingLots.query.count()
    total_spots = ParkingSpots.query.count()
    active_subscriptions = Subscriptions.query.filter_by(status='active').count()

    active_reservations = Reservations.query.filter_by(status='confirmed').count()
    ongoing_reservations = Reservations.query.filter_by(status='ongoing').count()

    cancelled_today = Reservations.query.filter(
        Reservations.status == 'cancelled',
        Reservations.start_time >= today_start,
        Reservations.start_time < tomorrow_start
    ).count()

    completed_today = Reservations.query.filter(
        Reservations.status == 'completed',
        Reservations.end_time >= today_start,
        Reservations.end_time < tomorrow_start
    ).count()

    revenue_today = db.session.query(func.sum(Payments.amount)).filter(
        Payments.payment_time >= today_start,
        Payments.payment_time < tomorrow_start,
        Payments.payment_status == 'completed'
    ).scalar() or 0.0

    # Revenue per lot
    lot_revenue = db.session.query(
        ParkingLots.name,
        func.coalesce(func.sum(Payments.amount), 0).label("revenue")
    ).join(Reservations, Reservations.lot_id == ParkingLots.id)\
        .join(Payments, Payments.reservation_id == Reservations.id)\
        .group_by(ParkingLots.name).all()

    revenue_per_lot = [{"lot": name, "revenue": float(rev)} for name, rev in lot_revenue]
    
    # Spot utilization percentage
    stats = db.session.query(
        func.count().label("total"),
        func.sum(case((ParkingSpots.status.in_(["occupied","reserved"]),1),else_=0)).label("used")).one()
    total_spots = stats.total

    spot_utilization = (stats.used / total_spots) * 100 if total_spots else 0

    cache_set("admin_dashboard", json.dumps({
        "total_users": total_users,
        "total_lots": total_lots,
        "total_spots": total_spots,
        "active_reservations": active_reservations,
        "ongoing_reservations": ongoing_reservations,
        "cancelled_today": cancelled_today,
        "completed_today": completed_today,
        "revenue_today": revenue_today,
        "active_subscriptions": active_subscriptions,
        "revenue_per_lot": revenue_per_lot,
        "spot_utilization": round(spot_utilization, 2)  # percentage (e.g. 65.32)
    }), ttl = 60)
    return {"success": True, "data": {
        "total_users": total_users,
        "total_lots": total_lots,
        "total_spots": total_spots,
        "active_reservations": active_reservations,
        "ongoing_reservations": ongoing_reservations,
        "cancelled_today": cancelled_today,
        "completed_today": completed_today,
        "revenue_today": revenue_today,
        "active_subscriptions": active_subscriptions,
        "revenue_per_lot": revenue_per_lot,
        "spot_utilization": round(spot_utilization, 2)  # percentage (e.g. 65.32)
    }}, 200

# ------------------ USER DASHBOARD SUMMARY ------------------ #
def get_user_dashboard_data(user_id):
    now = datetime.now(timezone.utc)

    active_res = Reservations.query.filter_by(user_id=user_id, status='confirmed').count()

    upcoming_res = Reservations.query.filter(
        Reservations.user_id == user_id,
        Reservations.start_time > now,
        Reservations.status == 'confirmed'
    ).count()

    completed_res = Reservations.query.filter_by(user_id=user_id, status='completed').count()

    total_spent = db.session.query(func.sum(Payments.amount)).join(Reservations).filter(
        Reservations.user_id == user_id,
        Payments.payment_status == 'completed'
    ).scalar() or 0.0

    subscription = Subscriptions.query.filter_by(user_id=user_id, status='active').order_by(
        Subscriptions.end_date.desc()
    ).first()

    sub_data = None
    if subscription:
        sub_data = {
            "lot": subscription.lot_info.name,
            "expires_on": subscription.end_date.strftime('%Y-%m-%d')
        }

    vehicle_count = Vehicles.query.filter_by(user_id=user_id).count()

    return {
        "success": True,
        "data": {
            "active_reservations": active_res,
            "upcoming_reservations": upcoming_res,
            "total_completed": completed_res,
            "total_spent": total_spent,
            "active_subscription": sub_data,
            "vehicle_count": vehicle_count
        }
    }, 200

# ------------------ ADMIN ANALYTICS ------------------ #
def get_admin_analytics(metric, interval):
    return generate_analytics(metric, interval)

# ------------------ USER ANALYTICS ------------------ #
def get_user_analytics(user_id, metric, interval):
    return generate_analytics(metric, interval, user_id)

# ------------------ SHARED ANALYTICS GENERATOR ------------------ #
def generate_analytics(metric, interval, user_id=None):
    model = None
    time_field = None

    if metric == "reservations":
        model = Reservations
        time_field = Reservations.start_time
    elif metric == "revenue":
        model = Payments
        time_field = Payments.payment_time
    elif metric == "subscriptions":
        model = Subscriptions
        time_field = Subscriptions.start_date
    elif metric == "users":
        model = Users
        time_field = Users.created_at
    else:
        return {"success": False, "message": "Invalid metric"}, 400

    now = datetime.now(timezone.utc)

    if interval == "daily":
        start_date = now - timedelta(days=7)
        trunc_func = func.strftime('%Y-%m-%d', time_field)
    elif interval == "weekly":
        start_date = now - timedelta(weeks=8)
        trunc_func = func.strftime('%Y-W%W', time_field)
    elif interval == "monthly":
        start_date = now - timedelta(days=30 * 6)
        trunc_func = func.strftime('%Y-%m', time_field)
    else:
        return {"success": False, "message": "Invalid interval"}, 400

    query = db.session.query(trunc_func.label('period'), func.count())
    if metric == "revenue":
        query = db.session.query(trunc_func.label('period'), func.sum(Payments.amount))
        query = query.filter(Payments.payment_status == 'completed')

    if user_id:
        if model == Reservations:
            query = db.session.query(trunc_func.label('period'), func.count()) \
                .select_from(Reservations) \
                .filter(Reservations.user_id == user_id)
        elif model == Payments:
            query = db.session.query(trunc_func.label('period'), func.sum(Payments.amount)) \
                .select_from(Payments) \
                .join(Reservations) \
                .filter(Reservations.user_id == user_id, Payments.payment_status == 'completed')
        elif model == Subscriptions:
            query = db.session.query(trunc_func.label('period'), func.count()) \
                .select_from(Subscriptions) \
                .filter(Subscriptions.user_id == user_id)
        else:
            query = query.filter(model.id == user_id)  # fallback

    query = query.filter(time_field >= start_date).group_by('period').order_by('period')
    results = query.all()

    labels = [r[0] if isinstance(r[0], str) else r[0].strftime("%Y-%m-%d") for r in results]
    values = [float(r[1]) for r in results]

    return {"success": True, "labels": labels, "values": values}, 200
