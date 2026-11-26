from unittest.mock import Mock

import pytest
import requests

from core.api_client import APIClient


def test_api_client_should_initialize(api_client):
    assert api_client.base_url == "https://jsonplaceholder.typicode.com"
    assert isinstance(api_client.session, requests.Session)


def test_api_client_should_configure_headers(api_client):
    assert api_client.session.headers["Accept"] == "application/json"
    assert api_client.session.headers["Content-Type"] == "application/json"


def test_api_client_should_execute_get_request(api_client):
    response = api_client.get("/posts/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_api_client_should_execute_post_request(api_client):
    payload = {
        "title": "QA Automation",
        "body": "API Testing Framework",
        "userId": 1,
    }

    response = api_client.post("/posts", json=payload)

    assert response.status_code == 201
    assert response.json()["title"] == payload["title"]


def test_api_client_should_execute_patch_request(monkeypatch):
    client = APIClient()
    mock_response = Mock(status_code=200)
    mock_request = Mock(return_value=mock_response)
    monkeypatch.setattr(client.session, "request", mock_request)

    response = client.patch("/posts/1", json={"title": "Updated title"})

    assert response is mock_response
    mock_request.assert_called_once_with(
        method="PATCH",
        url=f"{client.base_url}/posts/1",
        json={"title": "Updated title"},
        timeout=client.timeout,
    )


def test_api_client_should_reraise_request_exception(monkeypatch):
    client = APIClient()
    mock_request = Mock(side_effect=requests.ConnectionError("Connection failed"))
    monkeypatch.setattr(client.session, "request", mock_request)

    with pytest.raises(requests.ConnectionError, match="Connection failed"):
        client.get("/posts/1")

    mock_request.assert_called_once()


def test_api_client_should_close_session(monkeypatch):
    client = APIClient()
    mock_close = Mock()
    monkeypatch.setattr(client.session, "close", mock_close)

    client.close()

    mock_close.assert_called_once()


def test_api_client_should_execute_put_request(monkeypatch):
    client = APIClient()
    mock_response = Mock(status_code=200)
    mock_request = Mock(return_value=mock_response)

    monkeypatch.setattr(client.session, "request", mock_request)

    response = client.put(
        "/posts/1",
        json={"title": "Updated title"},
    )

    assert response is mock_response
    mock_request.assert_called_once_with(
        method="PUT",
        url=f"{client.base_url}/posts/1",
        json={"title": "Updated title"},
        timeout=client.timeout,
    )

def test_api_client_should_execute_delete_request(monkeypatch):
    client = APIClient()
    mock_response = Mock(status_code=200)
    mock_request = Mock(return_value=mock_response)

    monkeypatch.setattr(client.session, "request", mock_request)

    response = client.delete("/posts/1")

    assert response is mock_response
    mock_request.assert_called_once_with(
        method="DELETE",
        url=f"{client.base_url}/posts/1",
        timeout=client.timeout,
    )


def test_api_client_should_use_default_timeout(monkeypatch):
    client = APIClient()
    mock_response = Mock(status_code=200)
    mock_request = Mock(return_value=mock_response)

    monkeypatch.setattr(client.session, "request", mock_request)

    client.get("/posts/1")

    mock_request.assert_called_once_with(
        method="GET",
        url=f"{client.base_url}/posts/1",
        timeout=client.timeout,
    )


def test_api_client_should_allow_custom_timeout(monkeypatch):
    client = APIClient()
    mock_response = Mock(status_code=200)
    mock_request = Mock(return_value=mock_response)

    monkeypatch.setattr(client.session, "request", mock_request)

    client.get("/posts/1", timeout=3)

    mock_request.assert_called_once_with(
        method="GET",
        url=f"{client.base_url}/posts/1",
        timeout=3,
    )


def test_api_client_should_reject_zero_timeout():
    with pytest.raises(ValueError, match="Timeout must be a finite number greater than zero"):
        APIClient(timeout=0)

@pytest.mark.parametrize("timeout", [-1, -5, -10])
def test_api_client_should_reject_negative_timeout(timeout):
    with pytest.raises(ValueError, match="Timeout must be a finite number greater than zero"):
        APIClient(timeout=timeout)


def test_api_client_should_reject_string_timeout():
    with pytest.raises(TypeError, match="Timeout must be a number"):
        APIClient(timeout="abc")


@pytest.mark.parametrize("timeout", [True, False])
def test_api_client_should_reject_boolean_timeout(timeout):
    with pytest.raises(TypeError, match="Timeout must be a number"):
        APIClient(timeout=timeout)

def test_api_client_should_allow_float_timeout():
    client = APIClient(timeout=2.5)

    assert client.timeout == 2.5

@pytest.mark.parametrize(
    "timeout",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_api_client_should_reject_non_finite_timeout(timeout):
    with pytest.raises(
        ValueError,
        match="Timeout must be a finite number greater than zero",
    ):
        APIClient(timeout=timeout)

def test_api_client_should_support_context_manager():
    client = APIClient()

    with client as context:
        assert context is client

    client.close()

def test_api_client_should_close_session_after_context_manager():
    client = APIClient()

    with client as context:
        context.session.close = Mock()

    context.session.close.assert_called_once()

def test_api_client_should_close_session_when_exception_occurs():
    client = APIClient()

    with pytest.raises(RuntimeError, match="Test exception"):
        with client as context:
            context.session.close = Mock()
            raise RuntimeError("Test exception")

    context.session.close.assert_called_once()
