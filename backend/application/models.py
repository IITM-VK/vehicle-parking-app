from .extensions import db
from flask_security import UserMixin, RoleMixin
from datetime import datetime, timezone

class Users(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key = True)
    email = db.Column(db.String(255), unique = True, nullable = False, index=True)
    password = db.Column(db.String(255), nullable = False)
    username = db.Column(db.String(80), unique = True, nullable = False, index=True)
    active = db.Column(db.Boolean, default = True)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    # flask-security specific
    last_login_at = db.Column(db.DateTime())
    current_login_at = db.Column(db.DateTime())
    last_login_ip = db.Column(db.String(100))
    current_login_ip = db.Column(db.String(100))
    login_count = db.Column(db.Integer)
    fs_uniquifier = db.Column(db.String(255), unique = True, nullable = False)

    # Add relationships
    roles = db.relationship('Roles', backref = 'bearers', secondary='user_roles')
    profile = db.relationship("UserProfile", uselist=False, back_populates="user", cascade="all, delete")
    vehicles = db.relationship('Vehicles', backref='owner', cascade="all, delete-orphan")
    reservations = db.relationship('Reservations', backref='user', cascade="all, delete-orphan")
    subscriptions = db.relationship('Subscriptions', backref='subscriber', cascade="all, delete-orphan")
    notifications = db.relationship('Notifications', backref='recipient', cascade="all, delete-orphan")
    feedbacks = db.relationship('Feedbacks', backref='author', cascade="all, delete-orphan")
    activity_logs = db.relationship('ActivityLogs', backref='user', cascade="all, delete-orphan")
    export_logs = db.relationship('ExportLogs', backref='exporter', cascade="all, delete-orphan")
    favorite_lots = db.relationship('FavoriteLots', backref='user', cascade="all, delete-orphan")
    waitlist_entries = db.relationship('Waitlist', backref='user', cascade="all, delete-orphan")



class UserProfile(db.Model):
    __tablename__ = 'user_profile'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    full_name = db.Column(db.String(255), nullable = True)
    gender = db.Column(db.String(10), nullable = True)
    age = db.Column(db.Integer, nullable = True)
    phone_number = db.Column(db.String(20), nullable = True)
    profile_image_url = db.Column(db.String(255), nullable=True)
    address = db.Column(db.String(255), nullable = True)
    city = db.Column(db.String(255), nullable = True)
    state = db.Column(db.String(255), nullable = True)
    country = db.Column(db.String(255), nullable = True)
    postal_code = db.Column(db.String(10), nullable = True)
    notify_reminders = db.Column(db.Boolean, default=True)
    notify_reports   = db.Column(db.Boolean, default=True)
    # Add relationships
    user = db.relationship("Users", back_populates="profile")

class Roles(db.Model, RoleMixin):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String(255), unique = True, nullable  = False)
    description = db.Column(db.String(255), nullable = False)


class UserRoles(db.Model):
    __tablename__ = 'user_roles'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'))


class ParkingLots(db.Model):
    __tablename__ = 'parking_lots'
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String(255), nullable = False)
    location = db.Column(db.String(255), nullable = False)
    city = db.Column(db.String(80), nullable = False, index=True)  # e.g., New York
    capacity = db.Column(db.Integer, nullable = False)
    pricing_model = db.Column(db.String(255), nullable = False)  # e.g., hourly, daily, monthly
    pricing_rate = db.Column(db.Float, nullable = False)  # e.g., 2.5 for $2.50
    status = db.Column(db.Enum('open', 'closed', 'maintenance'), nullable = False, default='open')  # e.g., open, closed, under maintenance
    open_time = db.Column(db.Time, nullable = False)  # e.g., 08:00:00
    close_time = db.Column(db.Time, nullable = False)  # e.g., 20:00:00
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Add relationships
    spots = db.relationship('ParkingSpots', backref='lot', cascade="all, delete-orphan")
    reservations = db.relationship('Reservations', backref='lot', cascade="all, delete-orphan")
    subscriptions = db.relationship('Subscriptions', backref='lot_info', cascade="all, delete-orphan")
    feedbacks = db.relationship('Feedbacks', backref='lot_feedback', cascade="all, delete-orphan")
    favorite_users = db.relationship('FavoriteLots', backref='lot', cascade="all, delete-orphan")
    waitlist_entries = db.relationship('Waitlist', backref='lot', cascade="all, delete-orphan")


class ParkingSpots(db.Model):
    __tablename__ = 'parking_spots'
    id = db.Column(db.Integer, primary_key = True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'))
    spot_number = db.Column(db.String(10), nullable = False)  # e.g., A1, B2, etc.
    spot_type = db.Column(db.Enum('standard', 'compact', 'large', 'motorcycle', 'ev', 'accessible'), nullable = False)  # e.g., compact, standard, large, motorcycle, electric vehicle(EV)
    status = db.Column(db.Enum('available', 'occupied', 'reserved'), nullable = False, default = 'available')  # e.g., available, occupied, reserved

    # Add relationships
    reservations = db.relationship('Reservations', backref='spot', cascade="all, delete-orphan")

    __table_args__ = (
        db.Index('idx_spot_lot_status', 'lot_id', 'status'),
        db.Index('idx_spot_lot_type_status', 'lot_id', 'spot_type', 'status'),
    )


class Vehicles(db.Model):
    __tablename__ = 'vehicles'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    license_plate = db.Column(db.String(20), unique = True, nullable = False, index=True)  # e.g., ABC1234
    vehicle_type = db.Column(db.Enum('car', 'suv', 'pickup_truck', 'van', 'motorcycle', 'electric_car'), nullable = False)  # e.g., cars,motorcycles, pickup trucks, vans, SUVs, electric cars
    brand = db.Column(db.String(80), nullable = False)  # e.g., Toyota
    model = db.Column(db.String(80), nullable = False)  # e.g., Camry
    color = db.Column(db.String(80), nullable = False)  # e.g., Blue

    # Add relationships
    reservations = db.relationship('Reservations', backref='vehicle', cascade="all, delete-orphan")


class Reservations(db.Model):
    __tablename__ = 'reservations'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'))
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'))
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spots.id'))
    start_time = db.Column(db.DateTime, nullable = False)  # e.g., 2023-10-01 08:00:00
    end_time = db.Column(db.DateTime, nullable = False)  # e.g., 2023-10-01 10:00:00
    status = db.Column(db.Enum('confirmed', 'cancelled', 'completed', 'ongoing'), nullable = False)  # e.g., confirmed, cancelled, completed, Ongoing
    total_cost = db.Column(db.Float, nullable = False)  # e.g., 5.0 for $5.00
    extended = db.Column(db.Boolean, default=False)  # e.g., true or false

    # Add relationships
    payment = db.relationship('Payments', backref='reservation', uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint('spot_id', 'start_time', 'end_time', name='uq_spot_start_end'),
        db.Index('idx_res_user_status', 'user_id', 'status'),
        db.Index('idx_res_start_time', 'start_time'),
    )


class Payments(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key = True)
    reservation_id = db.Column(db.Integer, db.ForeignKey('reservations.id'), nullable = True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscriptions.id'), nullable = True)
    amount = db.Column(db.Float, nullable = False)  # e.g., 5.0 for $5.00
    payment_method = db.Column(db.String(255), nullable = False)  # e.g., credit card, PayPal
    payment_time = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)) # e.g., 2023-10-01 08:00:00
    payment_status = db.Column(db.Enum('completed', 'pending', 'failed', 'cancelled'), nullable = False)  # e.g., completed, pending, failed
    transaction_id = db.Column(db.String(255), unique = True, nullable = False)  # e.g., txn_123456


class Subscriptions(db.Model):
    __tablename__ = 'subscriptions'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'))
    subscription_type = db.Column(db.Enum('monthly', 'yearly'), nullable = False)  # e.g., monthly, yearly
    subscription_fee = db.Column(db.Float, nullable = False)  # e.g., 20.0 for $20.00
    start_date = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    end_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.Enum('active', 'expired', 'cancelled'), nullable = False)  # e.g., active, expired, cancelled


class Notifications(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    message = db.Column(db.String(255), nullable = False)  # e.g., Your reservation is confirmed
    notification_type = db.Column(db.String(255), nullable = False)  # e.g., info, warning, error
    is_read = db.Column(db.Boolean, default = False)  # e.g., true or false
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(255), nullable = False)  # e.g., sent, delivered, failed


class Feedbacks(db.Model):
    __tablename__ = 'feedbacks'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'))
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'))
    comments = db.Column(db.String(255), nullable = False)  # e.g., Great service!
    rating = db.Column(db.Integer, nullable = False)  # e.g., 1 to 5 stars
    feedback_type = db.Column(db.Enum('complaint', 'suggestion', 'compliment'), nullable = False)  # e.g., complaint, suggestion, compliment
    status = db.Column(db.String(255), nullable = False)  # e.g., new, in progress, resolved
    admin_reply = db.Column(db.String(255), nullable=True)  # e.g., Thank you for your feedback!
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))


class ExportLogs(db.Model):
    __tablename__ = 'export_logs'
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    export_type = db.Column(db.String(255), nullable = False)  # e.g., CSV, Excel
    export_time = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    status = db.Column(db.String(255), nullable = False)  # e.g., completed, failed
    file_url = db.Column(db.String(255), nullable = False)  # e.g., URL to the exported file


class ActivityLogs(db.Model):
    __tablename__ = 'activity_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action_type = db.Column(db.String(255), nullable=False)  # e.g., login, update, delete, export
    summary = db.Column(db.String(255), nullable=False)  # Short summary of the action
    target_table = db.Column(db.String(255), nullable=False)  # e.g., users, reservations
    target_id = db.Column(db.Integer, nullable=True)  # ID of affected record
    timestamp = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))


class FavoriteLots(db.Model):
    __tablename__ = 'favorite_lots'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'))
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        db.UniqueConstraint('user_id', 'lot_id', name='uq_user_lot_favorite'),
    )


class Waitlist(db.Model):
    __tablename__ = 'waitlist'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'))
    status = db.Column(db.String, nullable=False, default='waiting')
    spot_type   = db.Column(db.Enum('standard','compact','large','motorcycle','ev','accessible'), nullable=True)
    notified_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
