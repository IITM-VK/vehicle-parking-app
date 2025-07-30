import re

def is_valid_email(email: str) -> bool:
    # Validate email format using regex.
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None

def is_valid_username(username: str) -> bool:
    # Validate username format: alphanumeric, underscores, and hyphens.
    pattern = r'^[\w-]+$'
    return re.match(pattern, username) is not None

def is_strong_password(password: str) -> bool:
    # Minimum 8 chars, one uppercase, one lowercase, one digit, one special char
    pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_+=\-]).{8,}$'
    return re.match(pattern, password) is not None

def is_valid_phone(phone: str) -> bool:
    # Validate phone number format: 10 digits, optional country code
    pattern = r'^\+?\d{10,15}$'
    return re.match(pattern, phone) is not None

