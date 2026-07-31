import secrets
import jwt
from repositories.backend_repository import create_backend, get_backends_by_user_id
from services.auth_service import JWT_SECRET, JWT_ALGORITHM


def get_user_id_from_token(token):
    if not token:
        raise ValueError("token is required")

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload["user_id"]

    except jwt.ExpiredSignatureError:
        raise ValueError("Token expired")

    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")


def register_backend(token, service_name, target_url):
    if not token or not service_name or not target_url:
        raise ValueError("token, service_name and target_url are required")

    user_id = get_user_id_from_token(token)

    api_key = secrets.token_hex(32)

    return create_backend(user_id, service_name, target_url, api_key)


def get_user_backends(token):
    if not token:
        raise ValueError("token is required")

    user_id = get_user_id_from_token(token)

    return get_backends_by_user_id(user_id)