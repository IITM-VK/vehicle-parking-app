from application.extensions import db
from application.models import Reservations, ParkingSpots, Payments, Subscriptions, ParkingLots, Vehicles
from datetime import datetime, timedelta, timezone
import uuid
from sqlalchemy.orm import joinedload

# ----------------- Helper Functions ----------------- #

def parse_utc_iso(dt_str):
    return datetime.fromisoformat(dt_str).replace(tzinfo=timezone.utc)

def assign_available_spot(lot_id, spot_type):
    return ParkingSpots.query.filter_by(
        lot_id=lot_id,
        spot_type=spot_type,
        status="available"
    ).with_for_update(skip_locked=True).first()

def check_overlap(spot_id, start_time, end_time):
    return Reservations.query.filter(
        Reservations.spot_id == spot_id,
        Reservations.status.in_(["confirmed", "ongoing"]),
        Reservations.start_time < end_time,
        Reservations.end_time > start_time,
    ).first() is not None

def check_active_subscription(user_id, lot_id):
    now = datetime.now(timezone.utc)
    return Subscriptions.query.filter_by(
        user_id=user_id,
        lot_id=lot_id,
        status="active"
    ).filter(
        Subscriptions.start_date <= now,
        Subscriptions.end_date >= now
    ).first()

def calculate_dummy_cost(start_time, end_time, rate):
    hours = (end_time - start_time).total_seconds() / 3600
    return round(hours * rate, 2)

def create_dummy_payment(reservation_id, amount):
    payment = Payments(
        reservation_id=reservation_id,
        amount=amount,
        payment_method="dummy",
        payment_time=datetime.now(timezone.utc),
        payment_status="completed",
        transaction_id=f"DUMMY_TXN_{uuid.uuid4().hex[:10].upper()}"
    )
    db.session.add(payment)
    return payment

# ----------------- Core Reservation Functions ----------------- #

def create_reservation(data, user_id):
    required_fields = ["lot_id", "vehicle_id", "start_time", "end_time", "spot_type"]
    if not all(field in data for field in required_fields):
        return {"success": False, "message": "Missing required fields"}, 400

    lot = db.session.get(ParkingLots, data["lot_id"])
    if not lot or lot.status != "open":
        return {"success": False, "message": "Lot is not available"}, 400

    # Parse UTC start and end time
    start_time = parse_utc_iso(data["start_time"])
    end_time = parse_utc_iso(data["end_time"])

    if start_time >= end_time:
        return {"success": False, "message": "Invalid time range"}, 400
    
    if start_time < datetime.now(timezone.utc):
        return {"success": False, "message": "Cannot book a slot in the past"}, 400


    spot = assign_available_spot(data["lot_id"], data["spot_type"])
    if not spot:
        return {"success": False, "message": "No available spot found for that type"}, 404
    
    if check_overlap(spot.id, start_time, end_time):
        return {"success": False, "message": "Spot already booked for that time window"}, 409

    sub = check_active_subscription(user_id, data["lot_id"])
    cost = 0.0 if sub else calculate_dummy_cost(start_time, end_time, lot.pricing_rate)

    reservation = Reservations(
        user_id=user_id,
        vehicle_id=data["vehicle_id"],
        lot_id=data["lot_id"],
        spot_id=spot.id,
        start_time=start_time,
        end_time=end_time,
        status="confirmed",
        total_cost=cost
    )
    db.session.add(reservation)
    db.session.flush()

    spot.status = "reserved"
    payment = create_dummy_payment(reservation.id, cost)

    db.session.commit()
    return {
        "success": True,
        "message": "Reservation created",
        "reservation_id": reservation.id,
        "spot_number": spot.spot_number,
        "payment_status": payment.payment_status,
        "total_cost": cost
    }, 201

def start_reservation(reservation_id, user_id):
    res = db.session.get(Reservations, reservation_id)
    if not res or res.user_id != user_id or res.status != "confirmed":
        return {"success": False, "message": "Invalid reservation"}, 400

    res.status = "ongoing"
    res.spot.status = "occupied"
    db.session.commit()
    return {"success": True, "message": "Reservation started"}, 200

def complete_reservation(reservation_id, user_id):
    res = db.session.get(Reservations, reservation_id)
    if not res or res.user_id != user_id or res.status not in ["confirmed", "ongoing"]:
        return {"success": False, "message": "Invalid reservation"}, 400

    res.status = "completed"
    res.spot.status = "available"
    db.session.commit()
    return {"success": True, "message": "Reservation completed"}, 200

def cancel_reservation(reservation_id, user_id):
    res = db.session.get(Reservations,  reservation_id)
    if not res or res.user_id != user_id or res.status != "confirmed":
        return {"success": False, "message": "Cannot cancel"}, 400

    res.status = "cancelled"
    res.spot.status = "available"
    if res.payment:
        res.payment.payment_status = "cancelled"
    db.session.commit()
    return {"success": True, "message": "Reservation cancelled"}, 200

def extend_reservation(reservation_id, user_id, data):
    res = db.session.get(Reservations, reservation_id)
    if not res or res.user_id != user_id or res.status != "ongoing":
        return {"success": False, "message": "Cannot extend"}, 400

    new_end = parse_utc_iso(data.get("new_end_time"))
    if new_end <= res.end_time:
        return {"success": False, "message": "Invalid new end time"}, 400

    additional_cost = calculate_dummy_cost(res.end_time, new_end, res.lot.pricing_rate)
    res.end_time = new_end
    res.total_cost += additional_cost
    res.extended = True

    create_dummy_payment(res.id, additional_cost)
    db.session.commit()

    return {
        "success": True,
        "message": "Reservation extended",
        "new_end_time": new_end.isoformat(),
        "added_cost": additional_cost,
        "new_total": res.total_cost
    }, 200

def get_user_reservations(user_id, filters):
    page     = int(filters.pop("page", 1))
    per_page = int(filters.pop("per_page", 20))

    query = Reservations.query.filter_by(user_id=user_id).options(joinedload(Reservations.lot), joinedload(Reservations.spot), joinedload(Reservations.vehicle), joinedload(Reservations.payment))

    if "status" in filters:
        query = query.filter(Reservations.status == filters["status"])
    if "lot_id" in filters:
        query = query.filter(Reservations.lot_id == int(filters["lot_id"]))
    if "start_date" in filters:
        query = query.filter(Reservations.start_time >= parse_utc_iso(filters["start_date"]))
    if "end_date" in filters:
        query = query.filter(Reservations.end_time <= parse_utc_iso(filters["end_date"]))

    reservations = query.order_by(Reservations.start_time.desc()).paginate(page=page, per_page=per_page, error_out=False).items

    data = [{
        "id": r.id,
        "lot": r.lot.name if r.lot else None,
        "location": r.lot.location if r.lot else None,
        "spot_number": r.spot.spot_number if r.spot else None,
        "spot_type": r.spot.spot_type if r.spot else None,
        "vehicle": r.vehicle.license_plate if r.vehicle else None,
        "start_time": r.start_time.isoformat(),
        "end_time": r.end_time.isoformat(),
        "status": r.status,
        "total_cost": r.total_cost,
        "extended": r.extended if hasattr(r, "extended") else False
    } for r in reservations]

    return {"success": True, "reservations": data}, 200

def get_admin_reservations(filters):
    page     = int(filters.pop("page", 1))
    per_page = int(filters.pop("per_page", 20))

    query = Reservations.query

    # Handle user_id safely
    if "user_id" in filters and str(filters["user_id"]).strip():
        try:
            query = query.filter(Reservations.user_id == int(filters["user_id"]))
        except ValueError:
            pass  # Ignore invalid user_id filter

    # Handle status safely
    if "status" in filters and filters["status"].strip():
        query = query.filter(Reservations.status == filters["status"].strip())

    # Handle lot_id safely
    if "lot_id" in filters and str(filters["lot_id"]).strip():
        try:
            query = query.filter(Reservations.lot_id == int(filters["lot_id"]))
        except ValueError:
            pass  # Ignore invalid lot_id filter

    # Handle start_date safely
    if "start_date" in filters and filters["start_date"].strip():
        try:
            query = query.filter(Reservations.start_time >= parse_utc_iso(filters["start_date"]))
        except Exception:
            pass  # Ignore invalid date

    # Handle end_date safely
    if "end_date" in filters and filters["end_date"].strip():
        try:
            query = query.filter(Reservations.end_time <= parse_utc_iso(filters["end_date"]))
        except Exception:
            pass  # Ignore invalid date

    reservations = query.order_by(Reservations.start_time.desc()).paginate(page=page, per_page=per_page, error_out=False).items

    data = [{
        "id": r.id,
        "user_id": r.user_id,
        "lot": r.lot.name if r.lot else None,
        "spot_number": r.spot.spot_number if r.spot else None,
        "vehicle": r.vehicle.license_plate if r.vehicle else None,
        "start_time": r.start_time.isoformat(),
        "end_time": r.end_time.isoformat(),
        "status": r.status,
        "total_cost": r.total_cost,
        "extended": r.extended if hasattr(r, "extended") else False
    } for r in reservations]

    return {"success": True, "reservations": data}, 200
