from flask import Flask

from mock_api.routes import api


def create_app() -> Flask:
    """Cria e configura a aplicação Flask."""
    app = Flask(__name__)

    app.config["TESTING"] = True

    app.config["API_TOKENS"] = {
        "admin-test-token": {
            "username": "admin",
            "role": "admin",
        },
        "user-test-token": {
            "username": "user",
            "role": "user",
        },
    }

    app.register_blueprint(api)

    return app