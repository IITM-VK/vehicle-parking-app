from flask_restful import Resource
from flask_security import auth_required, roles_required, current_user
from application.services.notification_service import get_notifications_for_user, mark_notifications_read

class UserNotificationAPI(Resource):
    @auth_required("token")
    @roles_required("user")
    def get(self):
        return get_notifications_for_user(current_user.id)
    
    @auth_required("token")
    @roles_required("user")
    def patch(self):   # PATCH /api/user/notifications → mark all as read
        return mark_notifications_read(current_user.id)