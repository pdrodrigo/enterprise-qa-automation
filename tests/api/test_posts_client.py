
import allure
import pytest
from jsonschema import validate

from clients.posts_client import PostsClient


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Retrieve all posts")
@allure.severity(allure.severity_level.CRITICAL)
def test_should_get_all_posts(
    posts_client: PostsClient,
    post_schema: dict,
) -> None:
    with allure.step("Send GET request to retrieve all posts"):
        response = posts_client.get_all_posts()

    with allure.step("Validate HTTP response"):
        assert response.status_code == 200

    with allure.step("Validate response structure"):
        posts = response.json()

        assert isinstance(posts, list)
        assert len(posts) > 0

        for post in posts:
            validate(
                instance=post,
                schema=post_schema,
            )


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Retrieve post by ID")
@allure.severity(allure.severity_level.CRITICAL)
def test_should_get_post_by_id(
    posts_client: PostsClient,
    post_schema: dict,
):
    with allure.step("Send GET request for post ID 1"):
        response = posts_client.get_post(1)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 200

    with allure.step("Validate response against JSON Schema"):
        validate(
            instance=response.json(),
            schema=post_schema,
        )

    with allure.step("Validate returned post ID"):
        assert response.json()["id"] == 1


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Create a post")
@allure.severity(allure.severity_level.NORMAL)
def test_should_create_post(
    posts_client: PostsClient,
    post_schema: dict,
):
    payload = {
        "title": "Enterprise QA Automation",
        "body": "Testing API with Python and Pytest",
        "userId": 1,
    }

    with allure.step("Send POST request to create a post"):
        response = posts_client.create_post(payload)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 201

    with allure.step("Validate created post against JSON Schema"):
        validate(
            instance=response.json(),
            schema=post_schema,
        )

    with allure.step("Validate created post data"):
        assert response.json()["title"] == payload["title"]
        assert response.json()["userId"] == payload["userId"]


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Update a post")
@allure.severity(allure.severity_level.NORMAL)
def test_should_update_post(
    posts_client: PostsClient,
    post_schema: dict,
):
    payload = {
        "id": 1,
        "title": "Updated QA Automation",
        "body": "Updated test content",
        "userId": 1,
    }

    with allure.step("Send PUT request to update post ID 1"):
        response = posts_client.update_post(1, payload)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 200

    with allure.step("Validate updated post against JSON Schema"):
        validate(
            instance=response.json(),
            schema=post_schema,
        )

    with allure.step("Validate updated post data"):
        assert response.json()["title"] == payload["title"]
        assert response.json()["userId"] == payload["userId"]


@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Delete a post")
@allure.severity(allure.severity_level.NORMAL)
def test_should_delete_post(posts_client: PostsClient):
    with allure.step("Send DELETE request for post ID 1"):
        response = posts_client.delete_post(1)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 200
        assert response.json() == {}

@pytest.mark.parametrize("post_id", [9999, 0, -1])
@allure.epic("Enterprise QA Automation")
@allure.feature("Posts API")
@allure.story("Retrieve posts using invalid IDs")
@allure.severity(allure.severity_level.NORMAL)
def test_should_return_404_when_post_id_is_invalid(
    posts_client: PostsClient,
    post_id: int,
):
    with allure.step(f"Send GET request for post ID {post_id}"):
        response = posts_client.get_post(post_id)

    with allure.step("Validate HTTP response"):
        assert response.status_code == 404

    with allure.step("Validate empty response body"):
        assert response.json() == {}
