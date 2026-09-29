from application.extensions import get_celery
from datetime import datetime, timedelta, timezone


celery = get_celery()


@celery.task(name='send_daily_reminders', ignore_result=True)
def send_daily_reminders():
    from app import create_app
    app = create_app()
    with app.app_context():
        from application.models import Users, Reservations
        from application.utils.email import send_email
        today = datetime.now(timezone.utc).date()
        for user in Users.query.all():
            has_today = Reservations.query.filter(
                Reservations.user_id == user.id,
                Reservations.start_time >= datetime(today.year, today.month, today.day, tzinfo=timezone.utc),
                Reservations.status.in_(["confirmed", "ongoing"])
            ).first()
            if not has_today:
                send_email(user.email,
                    subject="🚗 Book your parking spot today!",
                    body=f"Hi {user.username},\n\nDon't forget to reserve a spot!")


@celery.task(name='send_monthly_activity_report', ignore_result=True)
def send_monthly_activity_report():
    from app import create_app
    app = create_app()
    with app.app_context():
        from application.models import Users, Reservations, ParkingLots
        from application.utils.email import send_email
        from application.utils.pdf_utils import render_activity_html
        today = datetime.now(timezone.utc).date()
        first_of_month = today.replace(day=1)
        last_month_start = (first_of_month - timedelta(days=1)).replace(day=1)
        last_month_end = first_of_month - timedelta(days=1)
        for user in Users.query.all():
            reservations = Reservations.query.filter(
                Reservations.user_id == user.id,
                Reservations.start_time >= last_month_start,
                Reservations.start_time <= last_month_end,
                Reservations.status == "completed"
            ).all()
            total_bookings = len(reservations)
            total_spent = sum(r.total_cost for r in reservations)
            lot_usage = {}
            for r in reservations:
                lot_usage[r.lot_id] = lot_usage.get(r.lot_id, 0) + 1
            most_used = "N/A"
            if lot_usage:
                lid = max(lot_usage, key=lot_usage.get)
                lot = ParkingLots.query.get(lid)
                most_used = lot.name if lot else f"Lot #{lid}"
            html = render_activity_html(user.username, total_bookings, total_spent, most_used)
            send_email(user.email, subject="📊 Your Monthly Parking Report", html=html)


@celery.task(name='auto_complete_reservations', ignore_result=True)
def auto_complete_reservations():
    """Runs every 5 min: completes past-end-time ongoing reservations."""
    from app import create_app
    app = create_app()
    with app.app_context():
        from application.models import Reservations
        from application.extensions import db
        now = datetime.now(timezone.utc)
        expired = Reservations.query.filter(
            Reservations.status == "ongoing",
            Reservations.end_time < now
        ).all()
        for res in expired:
            res.status = "completed"
            if res.spot:
                res.spot.status = "available"
        db.session.commit()