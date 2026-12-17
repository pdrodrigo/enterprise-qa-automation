import json
import time

import allure
import pytest
from flask import g, request

from config.settings import BASE_DIR, settings
from core.api_client import MAX_ATTACHMENT_SIZE, APIClient, mask_sensitive_data
from mock_api import create_app


def attach_json_evidence(data: object, name: str) -> None:
    """Anexa conteúdo JSON ao Allure, respeitando o limite de tamanho."""

    masked_data = mask_sensitive_data(data)
    content = json.dumps(
        masked_data,
        indent=4,
        ensure_ascii=False,
    )

    size_bytes = len(content.encode("utf-8"))

    if size_bytes <= MAX_ATTACHMENT_SIZE:
        allure.attach(
            content,
            name=name,
            attachment_type=allure.attachment_type.JSON,
        )
    else:
        warning = (
            "Conteúdo omitido do relatório Allure.\n"
            f"Tamanho original: {size_bytes} bytes.\n"
            f"Limite permitido: {MAX_ATTACHMENT_SIZE} bytes."
        )
        allure.attach(
            warning,
            name=f"{name} - Limite excedido",
            attachment_type=allure.attachment_type.TEXT,
        )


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
    """Disponibiliza um cliente HTTP com evidências no Allure."""

    app = create_app()
    app.config["TESTING"] = True

    @app.before_request
    def start_request_timer():
        g.qa_request_started_at = time.perf_counter()

    @app.after_request
    def attach_request_evidence(response):
        duration = (time.perf_counter() - g.qa_request_started_at) * 1000

        evidence = (
            f"Método: {request.method}\n"
            f"URL: {request.path}\n"
            f"Status HTTP: {response.status_code}\n"
            f"Tempo de resposta: {duration:.2f} ms\n"
            f"Content-Type: {response.content_type or 'Não informado'}"
        )

        allure.attach(
            evidence,
            name="Detalhes da requisição HTTP",
            attachment_type=allure.attachment_type.TEXT,
        )

        request_payload = request.get_json(silent=True)

        if request_payload is not None:
            attach_json_evidence(
                request_payload,
                "Payload da requisição HTTP",
            )

        response_payload = response.get_json(silent=True)

        if response_payload is not None:
            attach_json_evidence(
                response_payload,
                "Corpo da resposta HTTP",
            )

        return response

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
