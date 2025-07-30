from flask_restful import Api
from application.resources.auth import RegisterAPI, LoginAPI, LogoutAPI, ForgotPasswordAPI, ResetPasswordAPI
from application.resources.user import UserProfileAPI, ChangePasswordAPI, ProfilePictureAPI, DeactivateAccountAPI, UserVehicleAPI, UserVehicleDetailAPI, FavoriteLotsAPI, VehicleTypesAPI
from application.resources.lot import AdminLotAPI, AdminLotDetailAPI, AdminSpotAPI, AdminSpotDetailAPI, UserLotAPI
from application.resources.reservation import UserReservationAPI, UserReservationActionAPI,AdminReservationAPI
from application.resources.dashboard import AdminDashboardAPI, AdminAnalyticsAPI, UserDashboardAPI, UserAnalyticsAPI
from application.resources.export import UserExportAPI, ExportDownloadAPI, UserExportListAPI
from application.resources.notification import UserNotificationAPI
from application.resources.feedback import UserFeedbackAPI, AdminFeedbackListAPI, AdminFeedbackDetailAPI
from application.resources.admin import AdminUserListAPI, AdminUserDetailAPI, AdminUserStatusAPI, AdminActivityLogAPI
from application.resources.payment import UserPaymentHistoryAPI
from application.resources.subscription import UserSubscriptionAPI, UserSubscriptionCancelAPI, AdminAllSubscriptionsAPI, AdminLotSubscriptionsAPI
from application.resources.utility import RootAPI, HealthCheckAPI, ManifestAPI, ServiceWorkerAPI, AdminSettingsAPI, DatabaseBackupAPI



def register_routes(app):
    # Register all API routes with the Flask app.
    api = Api(app)

    # Auth routes
    api.add_resource(RegisterAPI, '/api/auth/register')
    api.add_resource(LoginAPI, '/api/auth/login')
    api.add_resource(LogoutAPI, '/api/auth/logout')
    api.add_resource(ForgotPasswordAPI, '/api/auth/forgot_password')
    api.add_resource(ResetPasswordAPI, '/api/auth/reset_password')

    # Profile routes
    api.add_resource(UserProfileAPI, '/api/user/profile')
    api.add_resource(ChangePasswordAPI, '/api/user/change_password')
    api.add_resource(ProfilePictureAPI, '/api/user/profile_picture')
    api.add_resource(DeactivateAccountAPI, '/api/user/deactivate_account')
    api.add_resource(UserVehicleAPI, '/api/user/vehicles')
    api.add_resource(UserVehicleDetailAPI, '/api/user/vehicles/<int:vehicle_id>')
    api.add_resource(FavoriteLotsAPI, '/api/user/favorite_lots', '/api/user/favorite_lots/<int:lot_id>')
    api.add_resource(VehicleTypesAPI, '/api/user/vehicle-types')

    # Lot and Spot routes
    api.add_resource(AdminLotAPI, '/api/admin/lots')
    api.add_resource(AdminLotDetailAPI, '/api/admin/lots/<int:lot_id>')
    api.add_resource(AdminSpotAPI, '/api/admin/lotspots/<int:lot_id>')
    api.add_resource(AdminSpotDetailAPI, '/api/admin/spots/<int:spot_id>')

    # User Lot routes
    api.add_resource(UserLotAPI, '/api/user/lots')

    # Reservation routes
    api.add_resource(UserReservationAPI, '/api/user/reservations')
    api.add_resource(UserReservationActionAPI, '/api/user/reservations/<int:reservation_id>')
    api.add_resource(AdminReservationAPI, '/api/admin/reservations')

    # Dashboard routes
    api.add_resource(AdminDashboardAPI, "/api/admin/dashboard")
    api.add_resource(AdminAnalyticsAPI, "/api/admin/analytics")
    api.add_resource(UserDashboardAPI, "/api/user/dashboard")
    api.add_resource(UserAnalyticsAPI, "/api/user/analytics")

    # Export and Notification routes
    api.add_resource(UserExportAPI, '/api/user/export')
    api.add_resource(UserExportListAPI, '/api/user/exports')
    api.add_resource(ExportDownloadAPI, '/api/user/export/download/<int:export_id>')
    api.add_resource(UserNotificationAPI, '/api/user/notifications')

    # Feedback routes
    api.add_resource(UserFeedbackAPI, '/api/user/feedback')
    api.add_resource(AdminFeedbackListAPI, '/api/admin/feedback')
    api.add_resource(AdminFeedbackDetailAPI, '/api/admin/feedback/<int:feedback_id>')

    # Admin routes
    api.add_resource(AdminUserListAPI, "/api/admin/users")
    api.add_resource(AdminUserDetailAPI, "/api/admin/users/<int:user_id>")
    api.add_resource(AdminUserStatusAPI, "/api/admin/users/<int:user_id>")
    api.add_resource(AdminActivityLogAPI, "/api/admin/activity")

    # Payment routes
    api.add_resource(UserPaymentHistoryAPI, '/api/user/payments')

    # Subscription routes
    api.add_resource(UserSubscriptionAPI, '/api/user/subscriptions')
    api.add_resource(UserSubscriptionCancelAPI, '/api/user/subscriptions/<int:subscription_id>')
    api.add_resource(AdminAllSubscriptionsAPI, '/api/admin/subscriptions')
    api.add_resource(AdminLotSubscriptionsAPI, '/api/admin/lots/<int:lot_id>/subscriptions')

    # Utility routes
    api.add_resource(RootAPI, '/')
    api.add_resource(HealthCheckAPI, '/api/healthz')
    api.add_resource(ManifestAPI, '/api/manifest')
    api.add_resource(ServiceWorkerAPI, '/api/service-worker')
    api.add_resource(AdminSettingsAPI, '/api/admin/settings')
    api.add_resource(DatabaseBackupAPI, '/api/admin/database/backup')