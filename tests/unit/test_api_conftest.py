import json
from unittest.mock import patch

import allure

from core.api_client import MAX_ATTACHMENT_SIZE
from tests.api.conftest import attach_json_evidence


def test_should_mask_sensitive_fields_in_allure_attachment():
    payload = {
        "username": "qa_user",
        "password": "MinhaSenhaSecreta123",
        "token": "TokenSuperSecreto456",
        "authorization": "Bearer CredencialSecreta789",
    }

    with patch("tests.api.conftest.allure.attach") as mock_attach:
        attach_json_evidence(payload, "Payload de segurança")

    attached_content = mock_attach.call_args.args[0]

    assert '"username": "qa_user"' in attached_content
    assert attached_content.count('"***MASKED***"') == 3

    assert "MinhaSenhaSecreta123" not in attached_content
    assert "TokenSuperSecreto456" not in attached_content
    assert "Bearer CredencialSecreta789" not in attached_content

    mock_attach.assert_called_once_with(
        attached_content,
        name="Payload de segurança",
        attachment_type=allure.attachment_type.JSON,
    )


def test_should_attach_warning_when_json_exceeds_size_limit():
    payload = {
        "content": "A" * (MAX_ATTACHMENT_SIZE + 100),
    }

    with patch("tests.api.conftest.allure.attach") as mock_attach:
        attach_json_evidence(payload, "Corpo da resposta HTTP")

    attached_content = mock_attach.call_args.args[0]

    assert "Conteúdo omitido do relatório Allure." in attached_content
    assert f"Limite permitido: {MAX_ATTACHMENT_SIZE} bytes." in attached_content

    mock_attach.assert_called_once_with(
        attached_content,
        name="Corpo da resposta HTTP - Limite excedido",
        attachment_type=allure.attachment_type.TEXT,
    )


def test_should_preserve_non_sensitive_json_fields():
    payload = {
        "userId": 1,
        "title": "Enterprise QA Automation",
        "password": "SenhaPrivada123",
    }

    with patch("tests.api.conftest.allure.attach") as mock_attach:
        attach_json_evidence(payload, "Payload de teste")

    attached_content = mock_attach.call_args.args[0]
    attached_data = json.loads(attached_content)

    assert attached_data["userId"] == 1
    assert attached_data["title"] == "Enterprise QA Automation"
    assert attached_data["password"] == "***MASKED***"
