import pytest


def test_should_create_post_successfully(mock_api_client):
    payload = {
        "userId": 1,
        "title": "Enterprise QA Automation",
        "body": "Testing our own REST API",
    }

    response = mock_api_client.post("/posts", json=payload)

    assert response.status_code == 201

    response_data = response.json

    assert response_data["id"] == 1
    assert response_data["userId"] == payload["userId"]
    assert response_data["title"] == payload["title"]
    assert response_data["body"] == payload["body"]


def test_should_not_return_sensitive_fields_in_created_post(
    mock_api_client,
):
    payload = {
        "userId": 1,
        "title": "Security Test",
        "body": "Testing sensitive data masking",
        "password": "MinhaSenhaSecreta123",
        "token": "TokenSuperSecreto456",
        "authorization": "Bearer CredencialSecreta789",
    }

    response = mock_api_client.post("/posts", json=payload)

    assert response.status_code == 201

    response_data = response.json

    assert response_data["title"] == payload["title"]
    assert "password" not in response_data
    assert "token" not in response_data
    assert "authorization" not in response_data


@pytest.mark.parametrize(
    ("payload", "expected_error"),
    [
        (
            {"title": "Test", "body": "Content"},
            "Missing required field: userId",
        ),
        (
            {"userId": "invalid", "title": "Test", "body": "Content"},
            "userId must be an integer",
        ),
        (
            {"userId": 0, "title": "Test", "body": "Content"},
            "userId must be positive",
        ),
        (
            {"userId": 1, "title": 123, "body": "Content"},
            "title must be a non-empty string",
        ),
        (
            {"userId": 1, "title": "Test", "body": ""},
            "body must be a non-empty string",
        ),
    ],
)
def test_should_reject_invalid_post_payload(
    mock_api_client,
    payload,
    expected_error,
):
    response = mock_api_client.post("/posts", json=payload)

    assert response.status_code == 400
    assert response.json["error"] == expected_error


def test_should_retrieve_all_posts(mock_api_client):
    payload = {
        "userId": 1,
        "title": "Enterprise QA Automation",
        "body": "Testing GET endpoint",
    }

    mock_api_client.post("/posts", json=payload)

    response = mock_api_client.get("/posts")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == payload["title"]


def test_should_retrieve_post_by_id(mock_api_client):
    payload = {
        "userId": 1,
        "title": "Test post",
        "body": "Testing retrieval by ID",
    }

    created_post = mock_api_client.post("/posts", json=payload).json
    post_id = created_post["id"]

    response = mock_api_client.get(f"/posts/{post_id}")

    assert response.status_code == 200
    assert response.json["id"] == post_id
    assert response.json["title"] == payload["title"]


def test_should_return_404_when_post_does_not_exist(mock_api_client):
    response = mock_api_client.get("/posts/9999")

    assert response.status_code == 404
    assert response.json["error"] == "Post not found"


def test_should_update_post_successfully(mock_api_client):
    payload = {
        "userId": 1,
        "title": "Updated Enterprise QA",
        "body": "Testing PUT endpoint",
    }

    created_post = mock_api_client.post("/posts", json=payload).json
    post_id = created_post["id"]

    updated_payload = {
        "userId": 2,
        "title": "Updated Post",
        "body": "Content successfully updated",
    }

    response = mock_api_client.put(
        f"/posts/{post_id}",
        json=updated_payload,
    )

    assert response.status_code == 200
    assert response.json["id"] == post_id
    assert response.json["userId"] == updated_payload["userId"]
    assert response.json["title"] == updated_payload["title"]
    assert response.json["body"] == updated_payload["body"]


def test_should_reject_update_with_invalid_payload(mock_api_client):
    payload = {
        "userId": 1,
        "title": "Enterprise QA",
        "body": "Testing PUT endpoint",
    }

    created_post = mock_api_client.post("/posts", json=payload).json
    post_id = created_post["id"]

    invalid_payload = {
        "userId": 0,
        "title": "Updated Post",
        "body": "Invalid content",
    }

    response = mock_api_client.put(
        f"/posts/{post_id}",
        json=invalid_payload,
    )

    assert response.status_code == 400
    assert response.json == {"error": "userId must be positive"}


def test_should_return_404_when_updating_nonexistent_post(mock_api_client):
    payload = {
        "userId": 1,
        "title": "Test",
        "body": "Test content",
    }

    response = mock_api_client.put("/posts/9999", json=payload)

    assert response.status_code == 404
    assert response.json["error"] == "Post not found"


def test_should_delete_post_successfully(mock_api_client):
    payload = {
        "userId": 1,
        "title": "Post to delete",
        "body": "Testing DELETE endpoint",
    }

    created_post = mock_api_client.post("/posts", json=payload).json
    post_id = created_post["id"]

    response = mock_api_client.delete(f"/posts/{post_id}")

    assert response.status_code == 204
    assert response.data == b""

    get_response = mock_api_client.get(f"/posts/{post_id}")
    assert get_response.status_code == 404


def test_should_return_404_when_deleting_nonexistent_post(mock_api_client):
    response = mock_api_client.delete("/posts/9999")

    assert response.status_code == 404
    assert response.json["error"] == "Post not found"


def test_should_return_401_without_authentication(mock_api_client):
    response = mock_api_client.get("/admin")

    assert response.status_code == 401
    assert response.json["error"] == "Authentication required"


def test_should_return_401_with_invalid_token(mock_api_client):
    headers = {
        "Authorization": "Bearer invalid-token",
    }

    response = mock_api_client.get("/admin", headers=headers)

    assert response.status_code == 401
    assert response.json["error"] == "Invalid token"


def test_should_return_403_when_user_has_insufficient_permissions(
    mock_api_client,
):
    headers = {
        "Authorization": "Bearer user-test-token",
    }

    response = mock_api_client.get("/admin", headers=headers)

    assert response.status_code == 403
    assert response.json["error"] == "Insufficient permissions"


def test_should_allow_admin_access(mock_api_client):
    headers = {
        "Authorization": "Bearer admin-test-token",
    }

    response = mock_api_client.get("/admin", headers=headers)

    assert response.status_code == 200
    assert response.json["message"] == "Welcome, administrator!"


def test_should_return_401_when_bearer_token_is_empty(mock_api_client):
    response = mock_api_client.get(
        "/admin",
        headers={"Authorization": "Bearer "},
    )

    assert response.status_code == 401
    assert response.json == {"error": "Invalid token"}
