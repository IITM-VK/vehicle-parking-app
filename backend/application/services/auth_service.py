import uuid
import random
from flask_security import hash_password, verify_password, login_user as flask_login_user, current_user
from application.extensions import db
from application.utils.cache import store_otp_redis, get_otp_redis, delete_otp_redis, increment_otp_attempts, get_otp_attempts, clear_otp_attempts
from application.utils.email import send_email
from application.utils.validators import is_strong_password
from application.models import UserProfile

def get_datastore():
    # Returns the datastore instance.
    from application.extensions import datastore
    return datastore

def register_user(email, username, password):
    # Check if the user already exists
    datastore = get_datastore()
    if datastore.find_user(email=email):
        return {'success': False, 'message': 'User already exists'}, 400
    # Validate password strength
    if not is_strong_password(password):
        return {'success': False, 'message': 'Password must be at least 8 characters long and contain at least one uppercase letter, one lowercase letter, one digit, and one special character.'}, 400
    
    # Create a new user
    user = datastore.create_user(
        email=email,
        username=username,
        password=hash_password(password),
        fs_uniquifier = str(uuid.uuid4()),
        active=True
    )
    datastore.add_role_to_user(user, 'user')
    db.session.commit()

    # ✅ Create a blank UserProfile for this new user
    profile = UserProfile(user_id=user.id)
    db.session.add(profile)
    db.session.commit()
    return {'success': True, 'message': 'User registered successfully'}, 201

def login_user(email, password):
    # Check if the user exists
    datastore = get_datastore()
    user = datastore.find_user(email=email)
    if not user:
        return {'success': False, 'message': 'User not found'}, 404

    # Verify password
    if not verify_password(password, user.password):
        return {'success': False, 'message': 'Invalid password'}, 401
    
    # Check if the user is active
    if not user.active:
        return {'success': False, 'message': 'User account is inactive'}, 403
    
    # prevent login if already authenticated
    if current_user.is_authenticated:
        return {'success': False, 'message': 'User already logged in'}, 400

    # Log in the user
    flask_login_user(user)
    db.session.commit()

    # Generate a token for the user
    token = user.get_auth_token()

    return {
        'success': True,
        'message': f'Welcome {user.username}',
        'user': {
            'id': user.id,
            'email': user.email,
            'username': user.username,
            'roles': [r.name for r in user.roles]
            },
            'response': {
                'Authentication-Token': token
            },
    }, 200

def send_otp(email):
    # Check if the user exists
    datastore = get_datastore()
    user = datastore.find_user(email = email)
    if not user:
        return {'success': False, 'message': 'User not found'}, 404
    
    # Generate a random OTP
    otp = str(random.randint(100000, 999999))
    # Store the OTP in Redis with a 10-minute expiration
    store_otp_redis(email, otp, ttl = 600)
    # Send the OTP to the user's email
    send_email(
        to = email,
        subject = "Your OTP Code",
        body = f"Your OTP code is {otp}. It is valid for 10 minutes."
    )
    return {'success': True, 'message': 'OTP sent successfully'}, 200

def verify_otp_and_reset_password(email, otp, new_password):
    # Check if the user exists
    datastore = get_datastore()
    user = datastore.find_user(email = email)
    if not user:
        return {'success': False, 'message': 'User not found'}, 404
    
    if get_otp_attempts(email) >= 5:
        return {'success': False, 'message': 'Too many attempts. Request a new OTP.'}, 429

    # Check if the OTP is valid
    stored_otp = get_otp_redis(email)
    if not stored_otp or stored_otp != otp:
        increment_otp_attempts(email)
        return {'success': False, 'message': 'Invalid or expired OTP'}, 400
    
    # Validate password strength
    if not is_strong_password(new_password):
        return {'success': False, 'message': 'Password must be at least 8 characters long and contain at least one uppercase letter, one lowercase letter, one digit, and one special character.'}, 400
    
    # Update the user's password
    user.password = hash_password(new_password)
    # Commit the changes to the database
    db.session.commit()
    
    # Delete the OTP from Redis
    delete_otp_redis(email)
    # Clear OTP attempts
    clear_otp_attempts(email)
    return {'success': True, 'message': 'Password reset successfully'}, 200