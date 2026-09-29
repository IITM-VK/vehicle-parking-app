
from flask_restful import Resource
from flask import request
from flask_security import auth_required, roles_required, current_user
from application.services.reservation_service import create_reservation, get_user_reservations, start_reservation, complete_reservation, cancel_reservation, extend_reservation, get_admin_reservations

# ------------------- USER RESERVATION ROUTES ------------------- #

class UserReservationAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def post(self):
        """Create a reservation"""
        data = request.get_json()
        return create_reservation(data, current_user.id)

    @auth_required('token')
    @roles_required('user')
    def get(self):
        """Get all my reservations with filters"""
        filters = request.args.to_dict()
        return get_user_reservations(current_user.id, filters)


class UserReservationActionAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def put(self, reservation_id):
        data = request.get_json()
        action = data.get("action")
        if action == "start":
            return start_reservation(reservation_id, current_user.id)
        elif action == "complete":
            return complete_reservation(reservation_id, current_user.id)
        elif action == "cancel":
            return cancel_reservation(reservation_id, current_user.id)
        elif action == "extend":
            data = request.get_json()
            return extend_reservation(reservation_id, current_user.id, data)
        return {"success": False, "message": "Invalid action"}, 400


# ------------------- ADMIN RESERVATION ROUTES ------------------- #

class AdminReservationAPI(Resource):
    @auth_required('token')
    @roles_required('admin')
    def get(self):
        """Admin: Get all reservations with filters"""
        filters = request.args.to_dict()
        return get_admin_reservations(filters)
