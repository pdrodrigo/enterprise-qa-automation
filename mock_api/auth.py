
from functools import wraps

from flask import current_app, jsonify, request


def require_role(required_role: str):
    """Protege uma rota exigindo autenticação e papel específico."""

    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            authorization = request.headers.get("Authorization", "")

            if not authorization.startswith("Bearer "):
                return jsonify({"error": "Authentication required"}), 401

            token = authorization.removeprefix("Bearer ").strip()

            if not token:
                return jsonify({"error": "Invalid token"}), 401

            users = current_app.config.get("API_TOKENS", {})
            user = users.get(token)

            if user is None:
                return jsonify({"error": "Invalid token"}), 401

            if user.get("role") != required_role:
                return jsonify({"error": "Insufficient permissions"}), 403

            return function(*args, **kwargs)

        return wrapper

    return decorator
