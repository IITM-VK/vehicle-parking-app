from application.extensions import get_celery, db
from application.models import Users, Reservations, Payments, Subscriptions, ParkingLots
from application.utils.email import send_email
from application.utils.pdf_utils import render_activity_html
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from app import app


def register_scheduler_tasks():
    celery = get_celery()

    @celery.task(name='send_daily_reminders')
    def send_daily_reminders():
        with app.app_context():
            today = datetime.utcnow().date()
            users = Users.query.all()

            for user in users:
                latest_reservation = Reservations.query.filter_by(user_id=user.id).order_by(
                    Reservations.start_time.desc()
                ).first()

                if not latest_reservation or latest_reservation.start_time.date() < today:
                    send_email(
                        user.email,
                        subject="🚗 Book Your Parking Spot Today!",
                        body=f"Hi {user.username},\n\nDon't forget to reserve your parking spot for today.\nBook now before it fills up!"
                    )

    @celery.task(name='send_monthly_activity_report')
    def send_monthly_activity_report():
        with app.app_context():
            today = datetime.utcnow().date()  # ← UTC
            first_of_month = today.replace(day=1)
            last_month_start = (first_of_month - timedelta(days=1)).replace(day=1)
            last_month_end = first_of_month - timedelta(days=1)

            users = Users.query.all()

            for user in users:
                reservations = Reservations.query.filter(
                    Reservations.user_id == user.id,
                    Reservations.start_time >= last_month_start,
                    Reservations.start_time <= last_month_end
                ).all()

                valid_reservations = [r for r in reservations if r.status.lower() == "completed"]

                total_bookings = len(valid_reservations)
                total_spent = sum(r.total_cost for r in valid_reservations)

                lot_usage = {}
                for r in valid_reservations:
                    lot_id = r.lot_id
                    if lot_id:
                        lot_usage[lot_id] = lot_usage.get(lot_id, 0) + 1

                most_used_lot = "N/A"
                if lot_usage:
                    most_used_lot_id = max(lot_usage, key=lot_usage.get)
                    most_lot = ParkingLots.query.get(most_used_lot_id)
                    most_used_lot = most_lot.name if most_lot else f"Lot ID {most_used_lot_id}"

                html = render_activity_html(user.username, total_bookings, total_spent, most_used_lot)

                send_email(
                    user.email,
                    subject="📊 Your Monthly Parking Report",
                    html=html
                )
