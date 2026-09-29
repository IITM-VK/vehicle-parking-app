# resources/utility.py
from flask_restful import Resource, reqparse
from flask import send_file, jsonify, current_app
from flask_security import roles_required, auth_required
from application.services import utility_service


class RootAPI(Resource):
    def get(self):
        return {"message": "🚀 Vehicle Parking API is running!"}, 200


class HealthCheckAPI(Resource):
    def get(self):
        return utility_service.get_health_status()


class ManifestAPI(Resource):
    def get(self):
        return utility_service.get_manifest()


class ServiceWorkerAPI(Resource):
    def get(self):
        return utility_service.get_service_worker()


class AdminSettingsAPI(Resource):
    @auth_required("token")
    @roles_required("admin")
    def get(self):
        return utility_service.get_settings()

    @auth_required("token")
    @roles_required("admin")
    def post(self):
        data = reqparse.RequestParser()
        data.add_argument("maintenance_mode", type=bool, required=False)
        data.add_argument("enable_pwa", type=bool, required=False)
        args = data.parse_args()
        return utility_service.update_settings(args)


class DatabaseBackupAPI(Resource):
    @auth_required("token")
    @roles_required("admin")
    def get(self):
        return utility_service.get_database_backup()
