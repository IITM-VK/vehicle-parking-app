from flask_restful import Resource
from flask import request
from flask_security import auth_required, roles_required, login_required, current_user, roles_accepted, logout_user
from application.services.auth_service import register_user, login_user, send_otp, verify_otp_and_reset_password
from application.utils.validators import is_valid_email, is_valid_username


class RegisterAPI(Resource):
    def post(self):
        data = request.get_json()

        email = data.get("email")
        username = data.get("username")
        password = data.get("password")
        confirm_password = data.get("confirm_password")

        # Basic validation
        if not all([email, username, password, confirm_password]):
            return {"success": False, "message": "All fields are required"}, 400
        if not is_valid_email(email):
            return {"success": False, "message": "Invalid email format"}, 400
        if not is_valid_username(username):
            return {"success": False, "message": "Invalid username format"}, 400
        if password != confirm_password:
            return {"success": False, "message": "Passwords do not match"}, 400

        return register_user(email, username, password)


class LoginAPI(Resource):
    def post(self):
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        if not all([email, password]):
            return {"success": False, "message": "Email and password are required"}, 400

        return login_user(email, password)


class LogoutAPI(Resource):
    @login_required
    def post(self):
        logout_user()
        return {"success": True, "message": "Logged out successfully"}, 200


class ForgotPasswordAPI(Resource):
    def post(self):
        data = request.get_json()
        email = data.get("email")

        if not email:
            return {"success": False, "message": "Email is required"}, 400
        if not is_valid_email(email):
            return {"success": False, "message": "Invalid email format"}, 400

        return send_otp(email)


class ResetPasswordAPI(Resource):
    def post(self):
        data = request.get_json()
        email = data.get("email")
        otp = data.get("otp")
        new_password = data.get("new_password")
        confirm_password = data.get("confirm_password")

        if not all([email, otp, new_password, confirm_password]):
            return {"success": False, "message": "All fields are required"}, 400
        if not is_valid_email(email):
            return {"success": False, "message": "Invalid email format"}, 400
        if new_password != confirm_password:
            return {"success": False, "message": "Passwords do not match"}, 400

        return verify_otp_and_reset_password(email, otp, new_password)