from flask_restful import Resource
from flask import request
from flask_security import auth_required, roles_required, current_user
from application.services.lot_service import get_all_parking_lots, create_parking_lot, get_parking_lot, update_parking_lot, delete_parking_lot, get_parking_spots_for_lot, get_parking_spot_detail, get_available_parking_lots

class AdminLotAPI(Resource):
    @auth_required('token')
    @roles_required('admin')
    def get(self):
        # Get all parking lots.
        return get_all_parking_lots()
    
    @auth_required('token')
    @roles_required('admin')
    def post(self):
        # Create a new parking lot.
        data = request.get_json()
        return create_parking_lot(data)


class AdminLotDetailAPI(Resource):
    @auth_required('token')
    @roles_required('admin')
    def get(self, lot_id):
        return get_parking_lot(lot_id)

    @auth_required('token')
    @roles_required('admin')
    def put(self, lot_id):
        data = request.get_json()
        return update_parking_lot(lot_id, data)

    @auth_required('token')
    @roles_required('admin')
    def delete(self, lot_id):
        return delete_parking_lot(lot_id)


class AdminSpotAPI(Resource):
    @auth_required('token')
    @roles_required('admin')
    def get(self, lot_id):
        return get_parking_spots_for_lot(lot_id)


class AdminSpotDetailAPI(Resource):
    @auth_required('token')
    @roles_required('admin')
    def get(self, spot_id):
        return get_parking_spot_detail(spot_id)

# User API

class UserLotAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def get(self):
        spot_type = request.args.get('spot_type')
        lots_data, status = get_available_parking_lots(spot_type)

        if not lots_data["lots"]:
            return {
                "success": False,
                "message": "No available lots found for the selected spot type."
            }, 404

        return lots_data, status