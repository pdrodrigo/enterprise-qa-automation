import json

import pytest
from jsonschema import Draft202012Validator

from config.settings import BASE_DIR


@pytest.fixture
def sgc_backlog_schema():
    """Carrega o contrato JSON do Backlog AGHU."""

    schema_path = BASE_DIR / "test_data" / "schemas" / "sgc_backlog.schema.json"

    with schema_path.open(encoding="utf-8") as file:
        return json.load(file)


@pytest.fixture
def sgc_backlog_payload():
    """Payload válido para simular uma resposta da API."""

    return {
        "id": 1,
        "status": "CONCLUIDA",
        "percentual": 100,
        "etapa": "Coleta e diagnóstico concluídos.",
        "erro": "",
        "resultado": {
            "caminho_csv": "relatorios/backlog.csv",
            "caminho_priorizacao": "relatorios/priorizacao.xlsx",
            "total_registros": 150,
            "diagnostico_backlog": {
                "total_chamados": 150,
                "chamados_pendentes": 100,
                "chamados_resolvidos": 50,
            },
        },
    }


def test_sgc_backlog_schema_is_valid(sgc_backlog_schema):
    """Valida a estrutura do próprio JSON Schema."""

    Draft202012Validator.check_schema(sgc_backlog_schema)


def test_sgc_backlog_payload_valid(
    sgc_backlog_schema,
    sgc_backlog_payload,
):
    """Aceita uma resposta válida da API."""

    Draft202012Validator(sgc_backlog_schema).validate(sgc_backlog_payload)


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", "1"),
        ("status", "FINALIZADO"),
        ("percentual", 101),
        ("percentual", -1),
        ("etapa", 123),
        ("erro", None),
    ],
)
def test_sgc_backlog_rejects_invalid_fields(
    sgc_backlog_schema,
    sgc_backlog_payload,
    field,
    value,
):
    """Rejeita campos com valores ou tipos incorretos."""

    sgc_backlog_payload[field] = value

    validator = Draft202012Validator(sgc_backlog_schema)

    assert not validator.is_valid(sgc_backlog_payload)


def test_sgc_backlog_rejects_missing_required_field(
    sgc_backlog_schema,
    sgc_backlog_payload,
):
    """Rejeita respostas sem campo obrigatório."""

    del sgc_backlog_payload["percentual"]

    validator = Draft202012Validator(sgc_backlog_schema)

    assert not validator.is_valid(sgc_backlog_payload)


def test_sgc_backlog_rejects_invalid_nested_result(
    sgc_backlog_schema,
    sgc_backlog_payload,
):
    """Rejeita total_registros com valor negativo."""

    sgc_backlog_payload["resultado"]["total_registros"] = -10

    validator = Draft202012Validator(sgc_backlog_schema)

    assert not validator.is_valid(sgc_backlog_payload)


def test_sgc_backlog_rejects_unexpected_property(
    sgc_backlog_schema,
    sgc_backlog_payload,
):
    """Rejeita propriedades não previstas no contrato."""

    sgc_backlog_payload["campo_inesperado"] = "valor"

    validator = Draft202012Validator(sgc_backlog_schema)

    assert not validator.is_valid(sgc_backlog_payload)
