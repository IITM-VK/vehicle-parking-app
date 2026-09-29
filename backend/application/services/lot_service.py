from application.extensions import db
from application.models import ParkingLots, ParkingSpots, Reservations
import string
from datetime import datetime
import json
from application.utils.cache import cache_get, cache_set, cache_delete
from sqlalchemy import case, func


def generate_spot_numbers(capacity):
    rows = list(string.ascii_uppercase)
    max_per_row = 20
    spot_numbers = []
    count = 0
    row_index = 0

    while count < capacity:
        for i in range(1, max_per_row + 1):
            if count >= capacity:
                break
            spot_numbers.append(f"{rows[row_index]}{i}")
            count += 1
        row_index += 1
    return spot_numbers

def compute_spot_distribution(capacity, overrides=None):
    default_ratio = {
        "compact": 0.15,
        "standard": 0.5,
        "large": 0.1,
        "motorcycle": 0.1,
        "ev": 0.1,
        "accessible": 0.05
    }

    spot_counts = {}
    remaining = capacity

    if overrides:
        total = sum(overrides.values())
        if total != capacity:
            return None, "Provided spot type counts do not sum to capacity."
        return overrides, None

    for key in list(default_ratio.keys())[:-1]:
        spot_counts[key] = int(capacity * default_ratio[key])
        remaining -= spot_counts[key]

    last_key = list(default_ratio.keys())[-1]
    spot_counts[last_key] = remaining
    return spot_counts, None

def create_parking_lot(data):
    required = ["name", "city", "location", "capacity", "pricing_model", "pricing_rate", "open_time", "close_time"]
    if not all(field in data for field in required):
        return {"success": False, "message": "Missing required fields"}, 400

    capacity = data["capacity"]
    overrides = data.get("spot_distribution")
    spot_counts, error = compute_spot_distribution(capacity, overrides)
    if error:
        return {"success": False, "message": error}, 400

    lot = ParkingLots(
        name=data["name"],
        location=data["location"],
        city = data["city"],
        capacity=capacity,
        pricing_model=data["pricing_model"],
        pricing_rate=data["pricing_rate"],
        open_time=datetime.strptime(data["open_time"], "%H:%M").time(),
        close_time=datetime.strptime(data["close_time"], "%H:%M").time(),
        status="open"
    )
    db.session.add(lot)
    db.session.flush()

    spot_numbers = generate_spot_numbers(capacity)
    spots = []
    i = 0
    for spot_type, count in spot_counts.items():
        for _ in range(count):
            spot = ParkingSpots(
                lot_id=lot.id,
                spot_number=spot_numbers[i],
                spot_type=spot_type,
                status="available"
            )
            spots.append(spot)
            i += 1

    db.session.add_all(spots)
    db.session.commit()
    cache_delete(LOTS_KEY)
    return {"success": True, "message": f"Lot created with {capacity} spots"}, 201

LOTS_KEY = "all_parking_lots"

def get_all_parking_lots():
    cached = cache_get(LOTS_KEY)
    if cached:
        return {"success": True, "lots": json.loads(cached)}, 200

    lots = ParkingLots.query.all()
    data = [{
        "id": lot.id,
        "name": lot.name,
        "location": lot.location,
        "city": lot.city,
        "capacity": lot.capacity,
        "pricing_model": lot.pricing_model,
        "price": lot.pricing_rate,
        "open_time": lot.open_time.strftime("%H:%M:%S") if lot.open_time else None,
        "close_time": lot.close_time.strftime("%H:%M:%S") if lot.close_time else None,
        "status": lot.status
    } for lot in lots]
    cache_set(LOTS_KEY, json.dumps(data))
    return {"success": True, "lots": data}, 200

def get_parking_lot(lot_id):
    lot = db.session.get(ParkingLots, lot_id)
    if not lot:
        return {"success": False, "message": "Lot not found"}, 404

    data = {
        "id": lot.id,
        "name": lot.name,
        "location": lot.location,
        "city": lot.city,
        "capacity": lot.capacity,
        "pricing_model": lot.pricing_model,
        "price": lot.pricing_rate,
        "open_time": lot.open_time.strftime("%H:%M:%S") if lot.open_time else None,
        "close_time": lot.close_time.strftime("%H:%M:%S") if lot.close_time else None,
        "status": lot.status,
        "spots": [{
            "id": s.id,
            "spot_number": s.spot_number,
            "status": s.status,
            "spot_type": s.spot_type
        } for s in lot.spots]
    }
    return {"success": True, "lot": data}, 200

def update_parking_lot(lot_id, data):
    lot = db.session.get(ParkingLots, lot_id)
    if not lot:
        return {"success": False, "message": "Lot not found"}, 404

    for field in ["name", "location", "pricing_model", "pricing_rate", "status"]:
        if field in data:
            setattr(lot, field, data[field])

    # Special handling for time fields
    if "open_time" in data:
        lot.open_time = datetime.strptime(data["open_time"], "%H:%M:%S").time()

    if "close_time" in data:
        lot.close_time = datetime.strptime(data["close_time"], "%H:%M:%S").time()

    # Step 2: Handle capacity change
    if "capacity" in data and data["capacity"] != lot.capacity:
        # Check if all current spots are available
        non_available = [s for s in lot.spots if s.status != "available"]
        if non_available:
            return {
                "success": False,
                "message": "Cannot change capacity unless all current spots are available"
            }, 400

        # Safe to delete and recreate spots
        new_capacity = data["capacity"]
        overrides = data.get("spot_distribution")
        spot_counts, error = compute_spot_distribution(new_capacity, overrides)
        if error:
            return {"success": False, "message": error}, 400

        # Delete all current spots
        for spot in lot.spots:
            db.session.delete(spot)
        db.session.flush()

        # Recreate spots
        spot_numbers = generate_spot_numbers(new_capacity)
        new_spots = []
        i = 0
        for spot_type, count in spot_counts.items():
            for _ in range(count):
                new_spots.append(ParkingSpots(
                    lot_id=lot.id,
                    spot_number=spot_numbers[i],
                    spot_type=spot_type,
                    status="available"
                ))
                i += 1

        db.session.add_all(new_spots)
        lot.capacity = new_capacity

    db.session.commit()
    cache_delete(LOTS_KEY)
    return {"success": True, "message": "Lot updated"}, 200

def delete_parking_lot(lot_id):
    lot = db.session.get(ParkingLots, lot_id)
    if not lot:
        return {"success": False, "message": "Lot not found"}, 404

    if any(s.status != "available" for s in lot.spots):
        return {"success": False, "message": "Cannot delete lot — some spots are not available"}, 400

    db.session.delete(lot)
    db.session.commit()
    cache_delete(LOTS_KEY)
    return {"success": True, "message": "Lot deleted"}, 200

def get_parking_spots_for_lot(lot_id):
    spots = db.session.query(ParkingSpots).filter_by(lot_id=lot_id).all()
    data = [{
        "id": s.id,
        "spot_number": s.spot_number,
        "status": s.status,
        "spot_type": s.spot_type
    } for s in spots]
    return {"success": True, "spots": data}, 200


def get_parking_spot_detail(spot_id):
    spot = db.session.get(ParkingSpots, spot_id)
    if not spot:
        return {"success": False, "message": "Spot not found"}, 404

    latest_reservation = db.session.query(Reservations).filter_by(spot_id=spot_id).order_by(Reservations.start_time.desc()).first()
    vehicle = None
    user = None

    if latest_reservation:
        if latest_reservation.vehicle:
            vehicle = {
                "license_plate": latest_reservation.vehicle.license_plate,
                "brand": latest_reservation.vehicle.brand,
                "model": latest_reservation.vehicle.model,
                "color": latest_reservation.vehicle.color,
                "vehicle_type": latest_reservation.vehicle.vehicle_type
            }

        if latest_reservation.user:
            user = {
                "id": latest_reservation.user.id,
                "name": latest_reservation.user.username,
                "email": latest_reservation.user.email
            }

    data = {
        "id": spot.id,
        "spot_number": spot.spot_number,
        "status": spot.status,
        "spot_type": spot.spot_type,
        "vehicle": vehicle,
        "user": user
    }

    return {"success": True, "spot": data}, 200


def get_available_parking_lots(spot_type=None):
    avail = case((ParkingSpots.status == "available", 1), else_=0)
    q = db.session.query(ParkingLots, func.sum(avail).label("available_spots"))\
        .join(ParkingSpots, ParkingSpots.lot_id == ParkingLots.id)\
        .filter(ParkingLots.status == "open")\
        .group_by(ParkingLots.id)\
        .having(func.sum(avail) > 0)
    if spot_type:
        q = q.filter(ParkingSpots.spot_type == spot_type)
    data = [{
        "id": lot.id, "name": lot.name, "location": lot.location,
        "city": lot.city, "available_spots": int(cnt),
        "pricing_model": lot.pricing_model, "pricing_rate": lot.pricing_rate,
        "open_time": lot.open_time.strftime("%H:%M") if lot.open_time else None,
        "close_time": lot.close_time.strftime("%H:%M") if lot.close_time else None,
    } for lot, cnt in q.all()]
    return {"success": True, "lots": data}, 200

