# resources/subscription.py
from flask_restful import Resource, reqparse
from flask import request
from flask_security import auth_required, roles_accepted
from application.services import subscription_service


class UserSubscriptionAPI(Resource):
    @auth_required("token")
    @roles_accepted("user")
    def get(self):
        return subscription_service.get_user_subscriptions()

    @auth_required("token")
    @roles_accepted("user")
    def post(self):
        data = request.get_json()
        return subscription_service.create_user_subscription(data)


class UserSubscriptionCancelAPI(Resource):
    @auth_required("token")
    @roles_accepted("user")
    def put(self, subscription_id):
        return subscription_service.cancel_user_subscription(subscription_id)


class AdminAllSubscriptionsAPI(Resource):
    @auth_required("token")
    @roles_accepted("admin")
    def get(self):
        return subscription_service.get_all_subscriptions()


class AdminLotSubscriptionsAPI(Resource):
    @auth_required("token")
    @roles_accepted("admin")
    def get(self, lot_id):
        return subscription_service.get_subscriptions_by_lot(lot_id)
