import os
import re
from PIL import Image
import io
from application.extensions import db
from application.models import UserProfile, Vehicles, FavoriteLots, ParkingLots
from flask_security import hash_password, verify_password
from werkzeug.utils import secure_filename
from application.utils.validators import is_valid_email, is_valid_username, is_valid_phone, is_strong_password


def get_user_profile(user):
    profile = user.profile
    if not profile:
        return {'success': False, 'message': 'User profile not found'}, 404
    
    return {
        'success': True,
        'profile': {
            'email': user.email,
            'username': user.username,
            'full_name': profile.full_name,
            'gender': profile.gender,
            'age': profile.age,
            'phone_number': profile.phone_number,
            'address': profile.address,
            'city': profile.city,
            'state': profile.state,
            'country': profile.country,
            'postal_code': profile.postal_code,
            'profile_image_url': profile.profile_image_url,
        }
    }, 200


def update_user_profile(user, data):
    profile = user.profile
    if not profile:
        return {'success': False, 'message': 'User profile not found'}, 404
    
    # validate email and username
    # Update email only if provided
    if "email" in data:
        if not is_valid_email(data["email"]):
            return {'success': False, 'message': 'Invalid email format'}, 400
        user.email = data["email"]
    # Update username only if provided
    if "username" in data:
        if not is_valid_username(data["username"]):
            return {'success': False, 'message': 'Invalid username format'}, 400
        user.username = data["username"]

    if "phone_number" in data:
        if not is_valid_phone(data["phone_number"]):
            return {'success': False, 'message': 'Invalid phone number format'}, 400
        profile.phone_number = data["phone_number"]

    
    # Update user fields
    # user.email = data.get("email", user.email)
    # user.username = data.get("username", user.username)

    # Update profile fields
    profile.full_name = data.get('full_name', profile.full_name)
    profile.gender = data.get('gender', profile.gender)
    profile.age = data.get('age', profile.age)
    profile.phone_number = data.get('phone_number', profile.phone_number)
    profile.address = data.get('address', profile.address)
    profile.city = data.get('city', profile.city)
    profile.state = data.get('state', profile.state)
    profile.country = data.get('country', profile.country)
    profile.postal_code = data.get('postal_code', profile.postal_code)

    db.session.commit()
    return {'success': True, 'message': 'Profile updated'}, 200


def change_user_password(user, data):
    old_password = data.get('old_password')
    new_password = data.get('new_password')
    confirm_password = data.get('confirm_password')

    if not all([old_password, new_password, confirm_password]):
        return {'success': False, 'message': 'All fields are required'}, 400

    # Validate old password
    if not verify_password(old_password, user.password):
        return {'success': False, 'message': 'Old password is incorrect'}, 400

    # Validate new password
    if not is_strong_password(new_password):
        return {'success': False, 'message': 'New password must be at least 8 characters long and contain at least one uppercase letter, one lowercase letter, one digit, and one special character.'}, 400

    # Check if new password and confirm password match
    if new_password != confirm_password:
        return {'success': False, 'message': 'New password and confirm password do not match'}, 400

    # Update password
    user.password = hash_password(new_password)
    db.session.commit()
    
    return {'success': True, 'message': 'Password changed successfully'}, 200


def update_profile_picture(user, file):
    if not file:
        return {"success": False, "message": "No file uploaded."}, 400

    file_bytes = file.read()
    try:
        img = Image.open(io.BytesIO(file_bytes))
        img.verify()
        if img.format not in ('JPEG', 'PNG', 'WEBP'):
            raise ValueError("Not an allowed image format")
    except Exception:
        return {"success": False, "message": "Only JPG, PNG, WEBP images are allowed."}, 400

    ext = file.filename.rsplit('.', 1)[-1].lower()
    safe_name = f"user_{user.id}_profile.{ext}"
    upload_dir = os.path.join("static", "uploads", "profiles")
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, safe_name)

    with open(filepath, 'wb') as f:
        f.write(file_bytes)

    user.profile.profile_image_url = f"/{filepath}"
    db.session.commit()
    return {"success": True, "message": "Profile picture updated.", "url": f"/{filepath}"}, 200

def delete_profile_picture(user):
    if not user.profile.profile_image_url:
        return {"success": False, "message": "No profile picture to delete."}, 400
    
    # Convert URL path to file system path
    relative_path = user.profile.profile_image_url.lstrip('/')
    full_path = os.path.join(os.getcwd(), relative_path)

    if os.path.exists(full_path):
        os.remove(full_path)
    
    user.profile.profile_image_url = None
    db.session.commit()
    return {"success": True, "message": "Profile picture deleted."}, 200


def deactivate_account(user):
    user.active = False
    db.session.commit()
    return {"success": True, "message": "Account deactivated."}, 200


def get_user_vehicles(user):
    vehicles = user.vehicles
    data = [{
        "id": v.id,
        "license_plate": v.license_plate,
        "vehicle_type": v.vehicle_type,
        "brand": v.brand,
        "model": v.model,
        "color": v.color
    } for v in vehicles]
    return {"success": True, "vehicles": data}, 200


def add_vehicle(user, data):
    required_fields = ["license_plate", "vehicle_type", "brand", "model", "color"]
    if not all(field in data and data[field] for field in required_fields):
        return {"success": False, "message": "All vehicle fields are required."}, 400

    if Vehicles.query.filter_by(license_plate=data["license_plate"]).first():
        return {"success": False, "message": "License plate already exists."}, 400

    vehicle = Vehicles(
        user_id=user.id,
        license_plate=data["license_plate"],
        vehicle_type=data["vehicle_type"],
        brand=data["brand"],
        model=data["model"],
        color=data["color"]
    )
    db.session.add(vehicle)
    db.session.commit()
    return {"success": True, "message": "Vehicle added."}, 201


def update_vehicle(user, vehicle_id, data):
    vehicle = Vehicles.query.filter_by(id=vehicle_id, user_id=user.id).first()
    if not vehicle:
        return {"success": False, "message": "Vehicle not found."}, 404

    vehicle.license_plate = data.get("license_plate", vehicle.license_plate)
    vehicle.vehicle_type = data.get("vehicle_type", vehicle.vehicle_type)
    vehicle.brand = data.get("brand", vehicle.brand)
    vehicle.model = data.get("model", vehicle.model)
    vehicle.color = data.get("color", vehicle.color)

    db.session.commit()
    return {"success": True, "message": "Vehicle updated."}, 200


def delete_vehicle(user, vehicle_id):
    vehicle = next((v for v in user.vehicles if v.id == vehicle_id), None)
    if not vehicle:
        return {"success": False, "message": "Vehicle not found."}, 404

    db.session.delete(vehicle)
    db.session.commit()
    return {"success": True, "message": "Vehicle deleted."}, 200


def get_favorite_lots(user):
    data = [{
        "id": fav.id,
        "lot_id": fav.lot_id,
        "name": fav.lot.name if fav.lot else "Unknown",
    } for fav in user.favorite_lots]
    return {"success": True, "favorite_lots": data}, 200


def add_favorite_lot(user, lot_id):
    if any(fav.lot_id == lot_id for fav in user.favorite_lots):
        return {"success": False, "message": "Already in favorites."}, 400

    lot = ParkingLots.query.get(lot_id)
    if not lot:
        return {"success": False, "message": "Parking lot not found."}, 404

    fav = FavoriteLots(user_id=user.id, lot_id=lot_id)
    db.session.add(fav)
    db.session.commit()
    return {"success": True, "message": "Added to favorites."}, 201


def remove_favorite_lot(user, lot_id):
    fav = next((f for f in user.favorite_lots if f.lot_id == lot_id), None)
    if not fav:
        return {"success": False, "message": "Not found in favorites."}, 404
    db.session.delete(fav)
    db.session.commit()
    return {"success": True, "message": "Removed from favorites."}, 200
