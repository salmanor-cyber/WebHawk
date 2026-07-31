from flask import Blueprint, request, jsonify
from http import HTTPStatus
from services.backend_service import register_backend, get_user_backends

backend_blueprint = Blueprint("backend", __name__)


@backend_blueprint.route("/backends/register", methods=["POST"])
def register_new_backend():
    try:
        data = request.get_json()

        token = data.get("token")
        service_name = data.get("service_name")
        target_url = data.get("target_url")

        backend = register_backend(token, service_name, target_url)

        return jsonify(backend), HTTPStatus.CREATED

    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    except Exception as error:
        return jsonify({"error": "Failed to register backend"}), HTTPStatus.INTERNAL_SERVER_ERROR


@backend_blueprint.route("/backends", methods=["GET"])
def get_backends():
    try:
        token = request.headers.get("Authorization", "").replace("Bearer ", "")

        backends = get_user_backends(token)

        return jsonify(backends), HTTPStatus.OK

    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    except Exception as error:
        return jsonify({"error": "Failed to fetch backends"}), HTTPStatus.INTERNAL_SERVER_ERROR