import redis
from flask import current_app

def get_redis():
    """
    Returns a Redis client instance.
    """
    return redis.Redis.from_url(
        current_app.config['CELERY_BROKER_URL'], decode_responses=True
    )

def store_otp_redis(email, otp, ttl=600):
    key = f"otp:{email}"
    get_redis().setex(key, ttl, otp)

def get_otp_redis(email):
    return get_redis().get(f"otp:{email}")

def delete_otp_redis(email):
    get_redis().delete(f"otp:{email}")
