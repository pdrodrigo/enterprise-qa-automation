import json

import pytest
from jsonschema import ValidationError, validate

from config.settings import BASE_DIR


@pytest.fixture
def post_schema() -> dict:
    """Carrega o contrato JSON Schema de posts."""

    schema_path = BASE_DIR / "test_data" / "schemas" / "post.schema.json"

    with schema_path.open(encoding="utf-8") as schema_file:
        return json.load(schema_file)


@pytest.fixture
def valid_post() -> dict:
    """Fornece um post válido para os testes."""

    return {
        "userId": 1,
        "id": 1,
        "title": "Enterprise QA Automation",
        "body": "Testing API contracts with JSON Schema",
    }


def test_should_accept_valid_post(post_schema: dict, valid_post: dict) -> None:
    validate(instance=valid_post, schema=post_schema)


@pytest.mark.parametrize(
    "invalid_field",
    ["userId", "id", "title", "body"],
)
def test_should_reject_missing_required_field(
    post_schema: dict,
    valid_post: dict,
    invalid_field: str,
) -> None:
    invalid_post = valid_post.copy()
    invalid_post.pop(invalid_field)

    with pytest.raises(ValidationError):
        validate(instance=invalid_post, schema=post_schema)


@pytest.mark.parametrize(
    ("field", "invalid_value"),
    [
        ("userId", "1"),
        ("id", "1"),
        ("title", 123),
        ("body", False),
    ],
)
def test_should_reject_invalid_field_type(
    post_schema: dict,
    valid_post: dict,
    field: str,
    invalid_value: object,
) -> None:
    invalid_post = valid_post.copy()
    invalid_post[field] = invalid_value

    with pytest.raises(ValidationError):
        validate(instance=invalid_post, schema=post_schema)


def test_should_reject_additional_properties(
    post_schema: dict,
    valid_post: dict,
) -> None:
    invalid_post = valid_post.copy()
    invalid_post["unexpectedField"] = "not allowed"

    with pytest.raises(ValidationError):
        validate(instance=invalid_post, schema=post_schema)


def test_should_reject_non_positive_identifiers(
    post_schema: dict,
    valid_post: dict,
) -> None:
    invalid_post = valid_post.copy()
    invalid_post["id"] = 0

    with pytest.raises(ValidationError):
        validate(instance=invalid_post, schema=post_schema)