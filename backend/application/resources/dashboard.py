# dashboard.py
from flask_restful import Resource
from flask import request
from flask_security import auth_required, roles_required, current_user
from application.services.dashboard_service import (
    get_admin_dashboard_data,
    get_admin_analytics,
    get_user_dashboard_data,
    get_user_analytics
)

# ------------------ ADMIN ------------------ #

class AdminDashboardAPI(Resource):
    @auth_required('token')
    @roles_required('admin')
    def get(self):
        return get_admin_dashboard_data()


class AdminAnalyticsAPI(Resource):
    @auth_required('token')
    @roles_required('admin')
    def get(self):
        metric = request.args.get("metric")
        interval = request.args.get("interval", "daily")
        return get_admin_analytics(metric, interval)


# ------------------ USER ------------------ #

class UserDashboardAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def get(self):
        return get_user_dashboard_data(current_user.id)


class UserAnalyticsAPI(Resource):
    @auth_required('token')
    @roles_required('user')
    def get(self):
        metric = request.args.get("metric")
        interval = request.args.get("interval", "weekly")
        return get_user_analytics(current_user.id, metric, interval)
