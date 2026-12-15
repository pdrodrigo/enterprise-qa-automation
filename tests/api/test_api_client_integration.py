import pytest


@pytest.mark.api
@pytest.mark.integration
def test_api_client_should_execute_get_request(api_client):
    response = api_client.get("/posts/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1


@pytest.mark.api
@pytest.mark.integration
def test_api_client_should_execute_post_request(api_client):
    payload = {
        "title": "QA Automation",
        "body": "API Testing Framework",
        "userId": 1,
    }

    response = api_client.post("/posts", json=payload)

    assert response.status_code == 201
    assert response.json()["title"] == payload["title"]
