
from unittest.mock import MagicMock

import allure
import pytest
from jsonschema import validate

from clients.posts_client import PostsClient


@pytest.fixture
def api_client_mock() -> MagicMock:
    """Cria um APIClient simulado, sem chamadas externas."""
    return MagicMock()


@pytest.fixture
def posts_client(api_client_mock: MagicMock) -> PostsClient:
    """Injeta o cliente HTTP simulado no PostsClient."""
    return PostsClient(api_client=api_client_mock)


def create_response(status_code: int, data: dict | list) -> MagicMock:
    """Cria uma resposta HTTP simulada."""
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = data
    return response


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Retrieve all posts")
@allure.severity(allure.severity_level.CRITICAL)
def test_should_get_all_posts(
    posts_client: PostsClient,
    api_client_mock: MagicMock,
    post_schema: dict,
) -> None:
    posts = [
        {
            "userId": 1,
            "id": 1,
            "title": "Enterprise QA Automation",
            "body": "Testing API with Python and Pytest",
        },
        {
            "userId": 2,
            "id": 2,
            "title": "API Testing",
            "body": "Automated API validation",
        },
    ]
    api_client_mock.get.return_value = create_response(200, posts)

    with allure.step("Send GET request to retrieve all posts"):
        response = posts_client.get_all_posts()

    with allure.step("Validate HTTP response"):
        assert response.status_code == 200

    with allure.step("Validate response structure"):
        result = response.json()

        assert isinstance(result, list)
        assert len(result) > 0

        for post in result:
            validate(instance=post, schema=post_schema)

    api_client_mock.get.assert_called_once_with("/posts")


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Retrieve post by ID")
@allure.severity(allure.severity_level.CRITICAL)
def test_should_get_post_by_id(
    posts_client: PostsClient,
    api_client_mock: MagicMock,
    post_schema: dict,
) -> None:
    post = {
        "userId": 1,
        "id": 1,
        "title": "Enterprise QA Automation",
        "body": "Testing API with Python and Pytest",
    }
    api_client_mock.get.return_value = create_response(200, post)

    with allure.step("Send GET request for post ID 1"):
        response = posts_client.get_post(1)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 200

    with allure.step("Validate response against JSON Schema"):
        validate(instance=response.json(), schema=post_schema)

    with allure.step("Validate returned post ID"):
        assert response.json()["id"] == 1

    api_client_mock.get.assert_called_once_with("/posts/1")


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Create a post")
@allure.severity(allure.severity_level.NORMAL)
def test_should_create_post(
    posts_client: PostsClient,
    api_client_mock: MagicMock,
    post_schema: dict,
) -> None:
    payload = {
        "title": "Enterprise QA Automation",
        "body": "Testing API with Python and Pytest",
        "userId": 1,
    }
    created_post = {**payload, "id": 101}
    api_client_mock.post.return_value = create_response(201, created_post)

    with allure.step("Send POST request to create a post"):
        response = posts_client.create_post(payload)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 201

    with allure.step("Validate created post against JSON Schema"):
        validate(instance=response.json(), schema=post_schema)

    with allure.step("Validate created post data"):
        assert response.json()["title"] == payload["title"]
        assert response.json()["userId"] == payload["userId"]

    api_client_mock.post.assert_called_once_with("/posts", json=payload)


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Update a post")
@allure.severity(allure.severity_level.NORMAL)
def test_should_update_post(
    posts_client: PostsClient,
    api_client_mock: MagicMock,
    post_schema: dict,
) -> None:
    payload = {
        "id": 1,
        "title": "Updated QA Automation",
        "body": "Updated test content",
        "userId": 1,
    }
    api_client_mock.put.return_value = create_response(200, payload)

    with allure.step("Send PUT request to update post ID 1"):
        response = posts_client.update_post(1, payload)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 200

    with allure.step("Validate updated post against JSON Schema"):
        validate(instance=response.json(), schema=post_schema)

    with allure.step("Validate updated post data"):
        assert response.json()["title"] == payload["title"]
        assert response.json()["userId"] == payload["userId"]

    api_client_mock.put.assert_called_once_with("/posts/1", json=payload)


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Delete a post")
@allure.severity(allure.severity_level.NORMAL)
def test_should_delete_post(
    posts_client: PostsClient,
    api_client_mock: MagicMock,
) -> None:
    api_client_mock.delete.return_value = create_response(200, {})

    with allure.step("Send DELETE request for post ID 1"):
        response = posts_client.delete_post(1)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 200
        assert response.json() == {}

    api_client_mock.delete.assert_called_once_with("/posts/1")


@pytest.mark.parametrize("post_id", [9999, 0, -1])
@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Retrieve posts using invalid IDs")
@allure.severity(allure.severity_level.NORMAL)
def test_should_return_404_when_post_id_is_invalid(
    posts_client: PostsClient,
    api_client_mock: MagicMock,
    post_id: int,
) -> None:
    api_client_mock.get.return_value = create_response(404, {})

    with allure.step(f"Send GET request for post ID {post_id}"):
        response = posts_client.get_post(post_id)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 404

    with allure.step("Validate empty response body"):
        assert response.json() == {}

    api_client_mock.get.assert_called_once_with(f"/posts/{post_id}")
