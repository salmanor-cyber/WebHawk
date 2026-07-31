from flask import Flask, request, jsonify
from http import HTTPStatus

app = Flask(__name__)


@app.route("/api/search", methods=["POST"])
def search():
    data = request.get_json()

    return jsonify({
        "message": "Request reached the real backend",
        "received_data": data
    }), HTTPStatus.OK


@app.route("/api/proxy-test", methods=["POST"])
def proxy_test():
    data = request.get_json()

    return jsonify({
        "message": "Proxy test reached the real backend",
        "received_data": data
    }), HTTPStatus.OK


if __name__ == "__main__":
    app.run(port=5001, debug=True)