# resources/payment.py
from flask_restful import Resource
from flask import request
from flask_security import auth_required, roles_accepted
from application.services import payment_service


class UserPaymentHistoryAPI(Resource):
    @auth_required("token")
    @roles_accepted("user")
    def get(self):
        filters = request.args
        return payment_service.get_user_payment_history(filters)
