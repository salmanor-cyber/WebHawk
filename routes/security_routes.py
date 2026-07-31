from flask import Blueprint, request, jsonify
from http import HTTPStatus
from services.security_service import scan_request_data, check_rate_limit

security_blueprint = Blueprint("security", __name__)


@security_blueprint.route("/security/scan", methods=["POST"])
def scan_security():
    try:
        data = request.get_json()

        backend_id = data.get("backend_id")
        request_data = data.get("request_data")
        method = request.method
        endpoint = request.path
        ip_address = request.remote_addr

        scan_result = scan_request_data(
            request_data,
            backend_id,
            method,
            endpoint,
            ip_address
        )

        if not scan_result["is_safe"]:
            return jsonify({
                "allowed": False,
                "message": "Request blocked",
                "attack_type": scan_result["attack_type"],
                "security_log": scan_result["security_log"]
            }), HTTPStatus.FORBIDDEN

        return jsonify({
            "allowed": True,
            "message": "Request is safe"
        }), HTTPStatus.OK

    except Exception as error:
        return jsonify({"error": "Failed to scan request"}), HTTPStatus.INTERNAL_SERVER_ERROR
    
@security_blueprint.route("/security/rate-limit", methods=["POST"])
def rate_limit():
    try:
        data = request.get_json()

        backend_id = data.get("backend_id")
        endpoint = data.get("endpoint")
        ip_address = request.remote_addr

        rate_limit_result = check_rate_limit(
            backend_id,
            endpoint,
            ip_address
        )

        if not rate_limit_result["is_allowed"]:
            return jsonify({
                "allowed": False,
                "message": "Too many requests",
                "attack_type": "Rate Limiting",
                "rate_limit": rate_limit_result["rate_limit"]
            }), HTTPStatus.TOO_MANY_REQUESTS

        return jsonify({
            "allowed": True,
            "message": "Request allowed",
            "rate_limit": rate_limit_result["rate_limit"]
        }), HTTPStatus.OK

    except Exception as error:
        return jsonify({"error": "Failed to check rate limit"}), HTTPStatus.INTERNAL_SERVER_ERROR