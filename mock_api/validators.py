
def validate_post_payload(data: object) -> str | None:
    """Valida os campos obrigatórios e os tipos de um post."""

    if not isinstance(data, dict):
        return "Invalid JSON payload"

    required_fields = ["userId", "title", "body"]

    for field in required_fields:
        if field not in data:
            return f"Missing required field: {field}"

    if not isinstance(data["userId"], int) or isinstance(data["userId"], bool):
        return "userId must be an integer"

    if data["userId"] <= 0:
        return "userId must be positive"

    if not isinstance(data["title"], str) or not data["title"].strip():
        return "title must be a non-empty string"

    if not isinstance(data["body"], str) or not data["body"].strip():
        return "body must be a non-empty string"

    return None
