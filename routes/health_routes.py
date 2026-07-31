from flask import Blueprint, jsonify
from http import HTTPStatus

health_blueprint = Blueprint("health", __name__)


@health_blueprint.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), HTTPStatus.OK