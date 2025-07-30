# resources/feedback.py
from flask import request, jsonify
from flask_security import auth_required, roles_required, current_user
from flask_restful import Resource
from application.services import feedback_service


class UserFeedbackAPI(Resource):
    @auth_required("token")
    def post(self):
        data = request.get_json()
        return feedback_service.submit_feedback(data, current_user.id)

    @auth_required("token")
    def get(self):
        return feedback_service.get_user_feedbacks(current_user.id)


class AdminFeedbackListAPI(Resource):
    @auth_required("token")
    @roles_required("admin")
    def get(self):
        filters = request.args
        return feedback_service.get_all_feedbacks(filters)


class AdminFeedbackDetailAPI(Resource):
    @auth_required("token")
    @roles_required("admin")
    def get(self, feedback_id):
        return feedback_service.get_feedback_detail(feedback_id)

    @auth_required("token")
    @roles_required("admin")
    def put(self, feedback_id):
        data = request.get_json()
        return feedback_service.reply_to_feedback(feedback_id, data)
