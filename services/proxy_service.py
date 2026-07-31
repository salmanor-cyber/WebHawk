import requests
from repositories.backend_repository import get_backend_by_api_key
from services.security_service import scan_request_data, check_rate_limit


def handle_proxy_request(api_key, endpoint, request_data, ip_address):
    if not api_key or not endpoint:
        raise ValueError("api_key and endpoint are required")

    backend = get_backend_by_api_key(api_key)

    if backend is None:
        raise ValueError("Invalid api key")

    rate_limit_result = check_rate_limit(
        backend["id"],
        endpoint,
        ip_address
    )

    if not rate_limit_result["is_allowed"]:
        return {
            "allowed": False,
            "message": "Too many requests",
            "attack_type": "Rate Limiting",
            "backend": backend,
            "rate_limit": rate_limit_result["rate_limit"]
        }

    scan_result = scan_request_data(
        request_data,
        backend["id"],
        "POST",
        endpoint,
        ip_address
    )

    if not scan_result["is_safe"]:
        return {
            "allowed": False,
            "message": "Request blocked",
            "attack_type": scan_result["attack_type"],
            "backend": backend,
            "security_log": scan_result["security_log"]
        }

    target_url = backend["target_url"] + endpoint

    backend_response = requests.post(
        target_url,
        json=request_data,
        timeout=5
    )

    return {
        "allowed": True,
        "message": "Request forwarded to backend",
        "backend": backend,
        "backend_status_code": backend_response.status_code,
        "backend_response": backend_response.json()
    }