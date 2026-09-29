from flask_restful import Resource, reqparse
from flask import request
from flask import current_app
from flask_security import current_user, auth_required, roles_required
from application.services.user_service import get_user_profile, update_user_profile, change_user_password, update_profile_picture, delete_profile_picture, deactivate_account, get_user_vehicles, add_vehicle, update_vehicle, delete_vehicle, get_favorite_lots, add_favorite_lot, remove_favorite_lot
from application.utils.validators import is_valid_email, is_valid_username
from application.models import Vehicles
from flask import jsonify


class UserProfileAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def get(self):
        return get_user_profile(current_user)

    @auth_required('token')
    @roles_required('user')
    def put(self):
        data = request.get_json()
        return update_user_profile(current_user, data)


class ChangePasswordAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def put(self):
        data = request.get_json()
        return change_user_password(current_user, data)


class ProfilePictureAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def post(self):
        file = request.files.get('image')
        return update_profile_picture(current_user, file)

    @auth_required('token')
    @roles_required('user')
    def delete(self):
        return delete_profile_picture(current_user)


class DeactivateAccountAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def post(self):
        return deactivate_account(current_user)
    

class UserVehicleAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def get(self):
        return get_user_vehicles(current_user)

    @auth_required('token')
    @roles_required('user')
    def post(self):
        data = request.get_json()
        return add_vehicle(current_user, data)


class UserVehicleDetailAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def put(self, vehicle_id):
        data = request.get_json()
        return update_vehicle(current_user, vehicle_id, data)

    @auth_required('token')
    @roles_required('user')
    def delete(self, vehicle_id):
        return delete_vehicle(current_user, vehicle_id)
    
class FavoriteLotsAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def get(self):
        return get_favorite_lots(current_user)

    @auth_required('token')
    @roles_required('user')
    def post(self, lot_id):
        return add_favorite_lot(current_user, lot_id)

    @auth_required('token')
    @roles_required('user')
    def delete(self, lot_id):
        return remove_favorite_lot(current_user, lot_id)
    
class VehicleTypesAPI(Resource):
    def get(self):
        # Get the enum values from the model column
        enum_values = Vehicles.__table__.columns['vehicle_type'].type.enums
        return jsonify({"types": enum_values})