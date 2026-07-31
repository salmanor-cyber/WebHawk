from flask import Blueprint, request, jsonify
from http import HTTPStatus
from services.proxy_service import handle_proxy_request

proxy_blueprint = Blueprint("proxy", __name__)


@proxy_blueprint.route("/proxy/request", methods=["POST"])
def proxy_request():
    try:
        data = request.get_json()

        api_key = data.get("api_key")
        endpoint = data.get("endpoint")
        request_data = data.get("request_data")
        ip_address = request.remote_addr

        result = handle_proxy_request(
            api_key,
            endpoint,
            request_data,
            ip_address
        )

        if not result["allowed"]:
            if result["attack_type"] == "Rate Limiting":
                return jsonify(result), HTTPStatus.TOO_MANY_REQUESTS

            return jsonify(result), HTTPStatus.FORBIDDEN

        return jsonify(result), HTTPStatus.OK

    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    except Exception as error:
        return jsonify({
            "error": "Failed to handle proxy request",
            "details": str(error)
        }), HTTPStatus.INTERNAL_SERVER_ERROR