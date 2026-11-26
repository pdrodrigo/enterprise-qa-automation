from flask import Blueprint, current_app, jsonify, request

from mock_api.auth import require_role
from mock_api.validators import validate_post_payload

api = Blueprint("api", __name__)

@api.route("/posts", methods=["GET"])
def get_posts():
    """Retorna todos os posts."""
    posts = current_app.config.setdefault("POSTS", {})
    return jsonify(list(posts.values())), 200


@api.route("/posts/<int:post_id>", methods=["GET"])
def get_post(post_id: int):
    """Retorna um post pelo ID."""
    posts = current_app.config.setdefault("POSTS", {})
    post = posts.get(post_id)

    if post is None:
        return jsonify({"error": "Post not found"}), 404

    return jsonify(post), 200


@api.route("/posts", methods=["POST"])
def create_post():
    """Cria um novo post."""
    posts = current_app.config.setdefault("POSTS", {})
    next_post_id = current_app.config.setdefault("NEXT_POST_ID", 1)

    data = request.get_json(silent=True)

    error = validate_post_payload(data)

    if error:
        return jsonify({"error": error}), 400

    post = {
        "id": next_post_id,
        "userId": data["userId"],
        "title": data["title"],
        "body": data["body"],
    }

    posts[next_post_id] = post
    current_app.config["NEXT_POST_ID"] = next_post_id + 1

    return jsonify(post), 201


@api.route("/posts/<int:post_id>", methods=["PUT"])
def update_post(post_id: int):
    """Atualiza um post existente."""
    posts = current_app.config.setdefault("POSTS", {})

    if post_id not in posts:
        return jsonify({"error": "Post not found"}), 404

    data = request.get_json(silent=True)

    error = validate_post_payload(data)

    if error:
        return jsonify({"error": error}), 400

    post = {
        "id": post_id,
        "userId": data["userId"],
        "title": data["title"],
        "body": data["body"],
    }

    posts[post_id] = post

    return jsonify(post), 200


@api.route("/posts/<int:post_id>", methods=["DELETE"])
def delete_post(post_id: int):
    """Exclui um post existente."""
    posts = current_app.config.setdefault("POSTS", {})

    if post_id not in posts:
        return jsonify({"error": "Post not found"}), 404

    del posts[post_id]

    return "", 204


@api.route("/admin", methods=["GET"])
@require_role("admin")
def admin_dashboard():
    """Endpoint exclusivo para administradores."""
    return jsonify({"message": "Welcome, administrator!"}), 200
