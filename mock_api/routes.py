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


@api.route("/__qa__/backlog-aghu", methods=["POST"])
def create_backlog_execution():
    """Cria uma execução simulada do diagnóstico Backlog AGHU."""

    executions = current_app.config.setdefault(
        "BACKLOG_EXECUTIONS",
        {},
    )

    next_id = current_app.config.setdefault(
        "NEXT_BACKLOG_ID",
        1,
    )

    execution = {
        "id": next_id,
        "status": "CONCLUIDA",
        "percentual": 100,
        "etapa": "Diagnóstico concluído",
        "erro": "",
        "resultado": {
            "caminho_csv": "mock/chamados_aghu.csv",
            "caminho_priorizacao": "mock/priorizacao_aghu.xlsx",
            "total_registros": 150,
            "diagnostico_backlog": {
                "total_chamados": 150,
                "chamados_pendentes": 100,
                "chamados_resolvidos": 50,
            },
        },
    }

    executions[next_id] = execution
    current_app.config["NEXT_BACKLOG_ID"] = next_id + 1

    return jsonify({
        "id": next_id,
        "mensagem": "Execução simulada criada com sucesso.",
    }), 201


@api.route(
    "/api/diagnostico-backlog-aghu/<int:execution_id>",
    methods=["GET"],
)
def get_backlog_execution(execution_id: int):
    """Consulta uma execução simulada do diagnóstico Backlog AGHU."""

    executions = current_app.config.setdefault(
        "BACKLOG_EXECUTIONS",
        {},
    )

    execution = executions.get(execution_id)

    if execution is None:
        return jsonify({
            "erro": "Execução do Backlog AGHU não encontrada",
        }), 404

    return jsonify(execution), 200
