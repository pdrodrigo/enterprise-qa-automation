import json

import pytest

from config.settings import BASE_DIR, settings
from core.api_client import APIClient
from mock_api import create_app


@pytest.fixture
def post_schema() -> dict:
    """Carrega o contrato JSON Schema de posts."""
    schema_path = BASE_DIR / "test_data" / "schemas" / "post.schema.json"

    with schema_path.open(encoding="utf-8") as schema_file:
        return json.load(schema_file)


@pytest.fixture
def sgc_backlog_schema() -> dict:
    """Carrega o contrato JSON Schema do Backlog AGHU."""

    schema_path = BASE_DIR / "test_data" / "schemas" / "sgc_backlog.schema.json"

    with schema_path.open(encoding="utf-8") as schema_file:
        return json.load(schema_file)


@pytest.fixture
def mock_api_client():
    """Disponibiliza um cliente HTTP para testar a API própria."""
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


@pytest.fixture
def sgc_api_client():
    """Disponibiliza uma sessão HTTP autenticada no SGC-Auditoria."""

    if not settings.SGC_TEST_USER or not settings.SGC_TEST_PASSWORD:
        pytest.fail("Credenciais de teste do SGC não configuradas.")

    with APIClient(base_url=settings.SGC_BASE_URL) as client:
        response = client.post(
            "/login",
            data={
                "usuario": settings.SGC_TEST_USER,
                "senha": settings.SGC_TEST_PASSWORD,
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "text/html",
            },
            allow_redirects=False,
        )

        assert response.status_code == 302, (
            f"Falha na autenticação do SGC. HTTP recebido: {response.status_code}"
        )

        yield client
