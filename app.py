from flask import Flask
from routes.health_routes import health_blueprint
from routes.auth_routes import auth_blueprint
from routes.backend_routes import backend_blueprint
from routes.security_routes import security_blueprint
from routes.proxy_routes import proxy_blueprint

app = Flask(__name__)

app.register_blueprint(health_blueprint)
app.register_blueprint(auth_blueprint)
app.register_blueprint(backend_blueprint)
app.register_blueprint(security_blueprint)
app.register_blueprint(proxy_blueprint)


if __name__ == "__main__":
    app.run(port=5000, debug=True)