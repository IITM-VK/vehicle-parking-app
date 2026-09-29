import redis
from flask import current_app

def get_redis():
    url = current_app.config.get('REDIS_URL', 'redis://localhost:6379/1')
    return redis.Redis.from_url(url, decode_responses=True)


def store_otp_redis(email, otp, ttl=600):
    key = f"otp:{email}"
    get_redis().setex(key, ttl, otp)

def get_otp_redis(email):
    return get_redis().get(f"otp:{email}")

def delete_otp_redis(email):
    get_redis().delete(f"otp:{email}")

def cache_set(key, value, ttl=60):
    get_redis().setex(key, ttl, value)

def cache_get(key):
    return get_redis().get(key)

def cache_delete(key):
    get_redis().delete(key)

def increment_otp_attempts(email):
    r = get_redis()
    attempts = r.incr(f"otp_attempts:{email}")
    r.expire(f"otp_attempts:{email}", 600)
    return attempts

def get_otp_attempts(email):
    val = get_redis().get(f"otp_attempts:{email}")
    return int(val) if val else 0

def clear_otp_attempts(email):
    get_redis().delete(f"otp_attempts:{email}")