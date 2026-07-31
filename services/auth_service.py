import os
import bcrypt
import jwt
from datetime import datetime, timedelta
from repositories.user_repository import create_user, get_user_by_email
from repositories.session_repository import create_session, deactivate_session


JWT_SECRET = os.environ.get("JWT_SECRET", "webhawk_secret_key")
JWT_ALGORITHM = "HS256"

def register_user(full_name, email, password):
    if not full_name or not email or not password:
        raise ValueError("full_name, email and password are required")

    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(password_bytes, salt).decode("utf-8")

    return create_user(full_name, email, password_hash)


def login_user(email, password, ip_address):
    if not email or not password:
        raise ValueError("email and password are required")

    user = get_user_by_email(email)

    if user is None:
        raise ValueError("Invalid email or password")

    password_bytes = password.encode("utf-8")
    password_hash_bytes = user["password_hash"].encode("utf-8")

    is_password_valid = bcrypt.checkpw(password_bytes, password_hash_bytes)

    if not is_password_valid:
        raise ValueError("Invalid email or password")

    expires_at = datetime.utcnow() + timedelta(hours=1)

    token_payload = {
        "user_id": user["id"],
        "email": user["email"],
        "exp": expires_at
    }

    token = jwt.encode(token_payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

    create_session(user["id"], token, ip_address, expires_at)

    return {
        "id": user["id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "token": token,
        "message": "Login successful"
    }


def logout_user(jwt_token):
    if not jwt_token:
        raise ValueError("Token is required")

    session = deactivate_session(jwt_token)

    if session is None:
        raise ValueError("Invalid token")

    return {
        "message": "Logout successful",
        "session": session
    }