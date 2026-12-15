import allure
import pytest
from jsonschema import validate

from clients.posts_client import PostsClient

pytestmark = [pytest.mark.api, pytest.mark.integration]

@pytest.fixture
def posts_client():
    """Disponibiliza o cliente da API de posts."""
    client = PostsClient()

    yield client

    client.api_client.close()


@allure.epic("API Automation")
@allure.feature("Contract Testing")
@allure.story("Consulta de post")
@allure.title("Validar contrato JSON da resposta GET /posts/1")
@allure.severity(allure.severity_level.CRITICAL)
def test_get_post_contract(
    posts_client: PostsClient,
    post_schema: dict,
) -> None:

    with allure.step("Consultar post pelo ID"):
        response = posts_client.get_post(1)

    with allure.step("Validar status HTTP"):
        assert response.status_code == 200

    with allure.step("Validar Content-Type"):
        assert "application/json" in response.headers["Content-Type"]

    with allure.step("Converter resposta para JSON"):
        response_data = response.json()

    with allure.step("Validar contrato JSON Schema"):
        validate(
            instance=response_data,
            schema=post_schema,
        )

    with allure.step("Confirmar identificação do post"):
        assert response_data["id"] == 1


@allure.epic("API Automation")
@allure.feature("Contract Testing")
@allure.story("Validação negativa de contrato")
@pytest.mark.parametrize(
    "invalid_post",
    [
        {
            "id": 1,
            "title": "Post",
            "body": "Content",
        },
        {
            "userId": "1",
            "id": 1,
            "title": "Post",
            "body": "Content",
        },
        {
            "userId": 1,
            "id": 1,
            "title": "Post",
            "body": "Content",
            "unexpectedField": "not allowed",
        },
    ],
    ids=[
        "missing-required-field",
        "invalid-field-type",
        "unexpected-property",
    ],
)
def test_should_reject_invalid_contract(
    post_schema: dict,
    invalid_post: dict,
) -> None:
    from jsonschema import ValidationError

    with pytest.raises(ValidationError):
        validate(
            instance=invalid_post,
            schema=post_schema,
        )


@allure.epic("API Automation")
@allure.feature("Contract Testing")
@allure.story("Criação de post")
@allure.title("Validar contrato JSON da criação de post")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_post_contract(
    posts_client: PostsClient,
    post_schema: dict,
) -> None:

    payload = {
        "userId": 1,
        "title": "QA Automation",
        "body": "Contract Testing POST",
    }

    with allure.step("Enviar requisição POST"):
        response = posts_client.create_post(payload)

    with allure.step("Validar status HTTP 201"):
        assert response.status_code == 201

    with allure.step("Converter resposta para JSON"):
        response_data = response.json()

    with allure.step("Validar contrato JSON Schema"):
        validate(
            instance=response_data,
            schema=post_schema,
        )

    with allure.step("Validar dados retornados"):
        assert response_data["userId"] == payload["userId"]
        assert response_data["title"] == payload["title"]
        assert response_data["body"] == payload["body"]
        assert isinstance(response_data["id"], int)
        assert response_data["id"] > 0


@allure.epic("API Automation")
@allure.feature("Contract Testing")
@allure.story("Atualização de post")
@allure.title("Validar contrato JSON da atualização de post")
@allure.severity(allure.severity_level.CRITICAL)
def test_update_post_contract(
    posts_client: PostsClient,
    post_schema: dict,
) -> None:

    payload = {
        "userId": 1,
        "id": 1,
        "title": "QA Automation - Updated",
        "body": "Contract Testing PUT",
    }

    with allure.step("Enviar requisição PUT"):
        response = posts_client.update_post(1, payload)

    with allure.step("Validar status HTTP 200"):
        assert response.status_code == 200

    with allure.step("Converter resposta para JSON"):
        response_data = response.json()

    with allure.step("Validar contrato JSON Schema"):
        validate(
            instance=response_data,
            schema=post_schema,
        )

    with allure.step("Validar dados atualizados"):
        assert response_data["userId"] == payload["userId"]
        assert response_data["id"] == payload["id"]
        assert response_data["title"] == payload["title"]
        assert response_data["body"] == payload["body"]


@allure.epic("API Automation")
@allure.feature("Contract Testing")
@allure.story("Exclusão de post")
@allure.title("Validar resposta da exclusão de post")
@allure.severity(allure.severity_level.CRITICAL)
def test_delete_post_contract(
    posts_client: PostsClient,
) -> None:

    with allure.step("Enviar requisição DELETE"):
        response = posts_client.delete_post(1)

    with allure.step("Validar status HTTP 200"):
        assert response.status_code == 200

    with allure.step("Validar Content-Type"):
        assert "application/json" in response.headers["Content-Type"]

    with allure.step("Validar resposta JSON"):
        response_data = response.json()

        assert response_data == {}
