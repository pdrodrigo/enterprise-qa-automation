
import pytest
from jsonschema import Draft202012Validator


@pytest.mark.api
def test_sgc_backlog_not_found(mock_api_client):
    """Valida a resposta para uma execução inexistente."""

    response = mock_api_client.get(
        "/api/diagnostico-backlog-aghu/999999",
    )

    assert response.status_code == 404
    assert response.json["erro"] == (
        "Execução do Backlog AGHU não encontrada"
    )


@pytest.mark.api
def test_sgc_backlog_qa_creation_and_retrieval(
    mock_api_client,
    sgc_backlog_schema,
):
    """Valida a criação e consulta de uma execução simulada."""

    response = mock_api_client.post(
        "/__qa__/backlog-aghu",
    )

    assert response.status_code == 201

    creation_payload = response.json

    assert isinstance(creation_payload["id"], int)
    assert creation_payload["mensagem"] == (
        "Execução simulada criada com sucesso."
    )

    execution_id = creation_payload["id"]

    response = mock_api_client.get(
        f"/api/diagnostico-backlog-aghu/{execution_id}",
    )

    assert response.status_code == 200

    payload = response.json

    Draft202012Validator(sgc_backlog_schema).validate(payload)

    assert payload["id"] == execution_id
    assert payload["status"] == "CONCLUIDA"
    assert payload["percentual"] == 100

    result = payload["resultado"]

    assert result["total_registros"] == 150
    assert result["diagnostico_backlog"]["total_chamados"] == 150
    assert result["diagnostico_backlog"]["chamados_pendentes"] == 100
    assert result["diagnostico_backlog"]["chamados_resolvidos"] == 50
