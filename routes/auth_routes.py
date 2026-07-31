from flask import Blueprint, request, jsonify
from http import HTTPStatus
from services.auth_service import register_user, login_user, logout_user

auth_blueprint = Blueprint("auth", __name__)


@auth_blueprint.route("/auth/register", methods=["POST"])
def register():
    try:
        data = request.get_json()

        full_name = data.get("full_name")
        email = data.get("email")
        password = data.get("password")

        new_user = register_user(full_name, email, password)

        return jsonify(new_user), HTTPStatus.CREATED

    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    except Exception as error:
        return jsonify({"error": "Failed to register user"}), HTTPStatus.INTERNAL_SERVER_ERROR


@auth_blueprint.route("/auth/login", methods=["POST"])
def login():
    try:
        data = request.get_json()

        email = data.get("email")
        password = data.get("password")

        ip_address = request.remote_addr

        user = login_user(email, password, ip_address)

        return jsonify(user), HTTPStatus.OK

    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    except Exception as error:
        return jsonify({"error": "Failed to login"}), HTTPStatus.INTERNAL_SERVER_ERROR
    
@auth_blueprint.route("/auth/logout", methods=["POST"])
def logout():
    try:
        data = request.get_json()

        token = data.get("token")

        result = logout_user(token)

        return jsonify(result), HTTPStatus.OK

    except ValueError as error:
        return jsonify({"error": str(error)}), HTTPStatus.BAD_REQUEST

    except Exception as error:
        return jsonify({"error": "Failed to logout"}), HTTPStatus.INTERNAL_SERVER_ERROR