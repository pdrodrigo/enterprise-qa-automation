import json

import pytest

from config.settings import BASE_DIR
from mock_api import create_app


@pytest.fixture
def post_schema() -> dict:
    """Carrega o contrato JSON Schema de posts."""
    schema_path = BASE_DIR / "test_data" / "schemas" / "post.schema.json"

    with schema_path.open(encoding="utf-8") as schema_file:
        return json.load(schema_file)

@pytest.fixture
def mock_api_client():
    """Disponibiliza um cliente HTTP para testar a API própria."""
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client