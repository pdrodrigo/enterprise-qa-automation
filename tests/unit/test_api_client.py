from unittest.mock import MagicMock, patch

import pytest

from core.api_client import APIClient, mask_sensitive_data


def test_mask_sensitive_fields():
    """Verifica o mascaramento dos campos sensíveis."""

    dados = {
        "usuario": "qa_automation",
        "password": "123456",
        "token": "abc123",
        "secret": "segredo",
        "api_key": "chave123",
    }

    resultado = mask_sensitive_data(dados)

    assert resultado["usuario"] == "qa_automation"
    assert resultado["password"] == "***MASKED***"
    assert resultado["token"] == "***MASKED***"
    assert resultado["secret"] == "***MASKED***"
    assert resultado["api_key"] == "***MASKED***"


def test_mask_sensitive_fields_nested():
    """Verifica o mascaramento em estruturas aninhadas."""

    dados = {
        "usuario": "qa",
        "perfil": {
            "access_token": "token123",
            "refresh_token": "refresh123",
        },
    }

    resultado = mask_sensitive_data(dados)

    assert resultado["usuario"] == "qa"
    assert resultado["perfil"]["access_token"] == "***MASKED***"
    assert resultado["perfil"]["refresh_token"] == "***MASKED***"


def test_mask_sensitive_fields_inside_lists():
    """Verifica o mascaramento dentro de listas."""

    dados = {
        "usuarios": [
            {"nome": "Pedro", "senha": "123456"},
            {"nome": "QA", "password": "abcdef"},
        ]
    }

    resultado = mask_sensitive_data(dados)

    assert resultado["usuarios"][0]["nome"] == "Pedro"
    assert resultado["usuarios"][0]["senha"] == "***MASKED***"
    assert resultado["usuarios"][1]["password"] == "***MASKED***"


def test_mask_sensitive_fields_case_insensitive():
    """Verifica se o mascaramento ignora diferenças entre maiúsculas e minúsculas."""

    dados = {
        "Password": "123456",
        "ACCESS_TOKEN": "abc123",
        "Authorization": "Bearer token123",
    }

    resultado = mask_sensitive_data(dados)

    assert resultado["Password"] == "***MASKED***"
    assert resultado["ACCESS_TOKEN"] == "***MASKED***"
    assert resultado["Authorization"] == "***MASKED***"


def test_mask_sensitive_data_preserves_regular_values():
    """Verifica se os dados não sensíveis permanecem inalterados."""

    dados = {
        "nome": "Pedro",
        "idade": 35,
        "ativo": True,
        "modulos": ["API", "UI", "Banco de dados"],
    }

    resultado = mask_sensitive_data(dados)

    assert resultado == dados


def test_mask_sensitive_data_preserves_original_data():
    """Verifica se os dados originais não são modificados."""

    dados = {
        "usuario": "qa",
        "password": "123456",
    }

    resultado = mask_sensitive_data(dados)

    assert dados["password"] == "123456"
    assert resultado["password"] == "***MASKED***"


def test_api_client_initialization():
    """Verifica a inicialização do cliente HTTP."""

    client = APIClient(
        base_url="https://api.exemplo.com/",
        timeout=5,
    )

    assert client.base_url == "https://api.exemplo.com"
    assert client.timeout == 5
    assert client.session is not None
    assert client.session.headers["Accept"] == "application/json"
    assert client.session.headers["Content-Type"] == "application/json"

    client.close()


@pytest.mark.parametrize(
    "timeout",
    [0, -1, float("inf"), float("nan")],
)
def test_api_client_rejects_invalid_timeout(timeout):
    """Verifica se o cliente rejeita timeouts inválidos."""

    with pytest.raises(ValueError):
        APIClient(
            base_url="https://api.exemplo.com",
            timeout=timeout,
        )


@pytest.mark.parametrize(
    "timeout",
    [True, "5"],
)
def test_api_client_rejects_invalid_timeout_type(timeout):
    """Verifica se o cliente rejeita tipos inválidos de timeout."""

    with pytest.raises(TypeError):
        APIClient(
            base_url="https://api.exemplo.com",
            timeout=timeout,
        )


@pytest.mark.parametrize(
    "method, endpoint, request_data",
    [
        ("get", "/health", {}),
        ("post", "/usuarios", {"json": {"nome": "Pedro"}}),
    ],
)
def test_api_client_http_requests(method, endpoint, request_data):
    """Verifica requisições HTTP GET e POST simuladas."""

    with (
        patch("core.api_client.requests.Session") as mock_session,
        patch("core.api_client.allure.attach"),
    ):
        client = APIClient(
            base_url="https://api.exemplo.com",
            timeout=5,
        )

        response_mock = MagicMock()
        response_mock.status_code = 200
        response_mock.headers = {"Content-Type": "application/json"}
        response_mock.json.return_value = {"status": "sucesso"}

        mock_session.return_value.request.return_value = response_mock

        metodo_http = getattr(client, method)
        response = metodo_http(endpoint, **request_data)

        assert response.status_code == 200

        argumentos_esperados = {
            "method": method.upper(),
            "url": f"https://api.exemplo.com{endpoint}",
            "timeout": 5,
            **request_data,
        }

        mock_session.return_value.request.assert_called_once_with(**argumentos_esperados)

        client.close()


def test_api_client_masks_sensitive_data_in_response():
    """Verifica se dados sensíveis são mascarados nas evidências Allure."""

    with (
        patch("core.api_client.requests.Session") as mock_session,
        patch("core.api_client.allure.attach") as mock_attach,
    ):
        client = APIClient(
            base_url="https://api.exemplo.com",
            timeout=5,
        )

        response_mock = MagicMock()
        response_mock.status_code = 200
        response_mock.headers = {"Content-Type": "application/json"}
        response_mock.json.return_value = {
            "usuario": "Pedro",
            "token": "token_secreto",
            "password": "senha_secreta",
        }

        mock_session.return_value.request.return_value = response_mock

        response = client.get("/usuarios/1")

        assert response.status_code == 200

        anexos = [chamada.args[0] for chamada in mock_attach.call_args_list]

        corpo_anexado = next(anexo for anexo in anexos if "***MASKED***" in anexo)

        assert "token_secreto" not in corpo_anexado
        assert "senha_secreta" not in corpo_anexado
        assert "***MASKED***" in corpo_anexado
        assert "Pedro" in corpo_anexado

        client.close()


def test_api_client_handles_non_json_response():
    """Verifica se o cliente trata respostas que não possuem JSON."""

    with (
        patch("core.api_client.requests.Session") as mock_session,
        patch("core.api_client.allure.attach") as mock_attach,
    ):
        client = APIClient(
            base_url="https://api.exemplo.com",
            timeout=5,
        )

        response_mock = MagicMock()
        response_mock.status_code = 200
        response_mock.headers = {"Content-Type": "text/plain"}
        response_mock.json.side_effect = ValueError("Resposta não contém JSON")

        mock_session.return_value.request.return_value = response_mock

        response = client.get("/status")

        assert response.status_code == 200

        nomes_anexos = [chamada.kwargs.get("name") for chamada in mock_attach.call_args_list]

        assert "Detalhes da requisição HTTP" in nomes_anexos
        assert "Corpo da resposta HTTP" not in nomes_anexos

        client.close()


def test_api_client_does_not_attach_oversized_response():
    """Verifica o limite de tamanho das evidências do Allure."""

    with (
        patch("core.api_client.requests.Session") as mock_session,
        patch("core.api_client.allure.attach") as mock_attach,
    ):
        client = APIClient(
            base_url="https://api.exemplo.com",
            timeout=5,
        )

        response_mock = MagicMock()
        response_mock.status_code = 200
        response_mock.headers = {"Content-Type": "application/json"}
        response_mock.json.return_value = {"dados": "A" * 15_000}

        mock_session.return_value.request.return_value = response_mock

        response = client.get("/relatorio")

        assert response.status_code == 200

        nomes_anexos = [chamada.kwargs.get("name") for chamada in mock_attach.call_args_list]

        assert "Corpo da resposta HTTP - Limite excedido" in nomes_anexos

        assert "Corpo da resposta HTTP" not in nomes_anexos

        client.close()


def test_api_client_propagates_connection_error():
    """Verifica se erros de conexão são registrados e propagados."""

    import requests

    with (
        patch("core.api_client.requests.Session") as mock_session,
        patch("core.api_client.logger.exception") as mock_logger,
    ):
        client = APIClient(
            base_url="https://api.exemplo.com",
            timeout=5,
        )

        mock_session.return_value.request.side_effect = requests.ConnectionError("Falha de conexão")

        with pytest.raises(requests.ConnectionError):
            client.get("/usuarios")

        mock_logger.assert_called_once()

        client.close()


@pytest.mark.parametrize(
    "method, expected_method",
    [
        ("put", "PUT"),
        ("patch", "PATCH"),
        ("delete", "DELETE"),
    ],
)
def test_api_client_http_methods(method, expected_method):
    """Verifica os métodos HTTP PUT, PATCH e DELETE."""

    with (
        patch("core.api_client.requests.Session") as mock_session,
        patch("core.api_client.allure.attach"),
    ):
        client = APIClient(
            base_url="https://api.exemplo.com",
            timeout=5,
        )

        response_mock = MagicMock()
        response_mock.status_code = 200
        response_mock.headers = {"Content-Type": "application/json"}
        response_mock.json.return_value = {"status": "sucesso"}

        mock_session.return_value.request.return_value = response_mock

        metodo_http = getattr(client, method)
        response = metodo_http("/usuarios/1")

        assert response.status_code == 200

        mock_session.return_value.request.assert_called_once_with(
            method=expected_method,
            url="https://api.exemplo.com/usuarios/1",
            timeout=5,
        )

        client.close()


def test_api_client_close_session():
    """Verifica se a sessão HTTP é encerrada corretamente."""

    with patch("core.api_client.requests.Session") as mock_session:
        client = APIClient(
            base_url="https://api.exemplo.com",
            timeout=5,
        )

        client.close()

        mock_session.return_value.close.assert_called_once()


def test_api_client_context_manager():
    """Verifica se a sessão é encerrada ao sair do contexto."""

    with patch("core.api_client.requests.Session") as mock_session:
        with APIClient(
            base_url="https://api.exemplo.com",
            timeout=5,
        ) as client:
            assert client.session is not None

        mock_session.return_value.close.assert_called_once()
