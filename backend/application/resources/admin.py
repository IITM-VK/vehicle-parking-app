# resources/admin.py
from flask_restful import Resource
from flask import request
from flask_security import auth_required, roles_required
from application.services import admin_service


class AdminUserListAPI(Resource):
    @auth_required("token")
    @roles_required("admin")
    def get(self):
        filters = request.args
        return admin_service.get_all_users(filters)


class AdminUserDetailAPI(Resource):
    @auth_required("token")
    @roles_required("admin")
    def get(self, user_id):
        return admin_service.get_user_detail(user_id)


class AdminUserStatusAPI(Resource):
    @auth_required("token")
    @roles_required("admin")
    def put(self, user_id):
        data = request.get_json()
        return admin_service.update_user_status(user_id, data)


class AdminActivityLogAPI(Resource):
    @auth_required("token")
    @roles_required("admin")
    def get(self):
        filters = request.args
        return admin_service.get_activity_logs(filters)
