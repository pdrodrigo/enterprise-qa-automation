
import pytest

from mock_api.validators import validate_post_payload


@pytest.mark.parametrize(
    "payload, expected_error",
    [
        (
            {"userId": 1, "title": "Test", "body": "Content"},
            None,
        ),
        (
            {"title": "Test", "body": "Content"},
            "Missing required field: userId",
        ),
        (
            {"userId": "abc", "title": "Test", "body": "Content"},
            "userId must be an integer",
        ),
        (
            {"userId": 0, "title": "Test", "body": "Content"},
            "userId must be positive",
        ),
        (
            {"userId": 1, "title": "", "body": "Content"},
            "title must be a non-empty string",
        ),
        (
            {"userId": 1, "title": "Test", "body": ""},
            "body must be a non-empty string",
        ),
        (
            None,
            "Invalid JSON payload",
        ),
        (
            {"userId": True, "title": "Test", "body": "Content"},
            "userId must be an integer",
        ),
        (
            {"userId": -1, "title": "Test", "body": "Content"},
            "userId must be positive",
        ),
        (
            {"userId": 1, "title": "   ", "body": "Content"},
            "title must be a non-empty string",
        ),
        (
            {"userId": 1, "title": "Test", "body": "   "},
            "body must be a non-empty string",
        ),
        (
            ["invalid", "payload"],
            "Invalid JSON payload",
        ),
        (
            "invalid payload",
            "Invalid JSON payload",
        ),
        (
            {"userId": 1, "body": "Content"},
            "Missing required field: title",
        ),
        (
            {"userId": 1, "title": "Test"},
            "Missing required field: body",
        ),
        (
            {"userId": 1.5, "title": "Test", "body": "Content"},
            "userId must be an integer",
        ),
        
    ],
)
def test_should_validate_post_payload(payload, expected_error):
    """Valida payloads de post válidos e inválidos."""
    result = validate_post_payload(payload)

    assert result == expected_error
