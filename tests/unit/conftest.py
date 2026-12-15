import pytest


def pytest_collection_modifyitems(items):
    """Adiciona automaticamente o marcador unit aos testes desta pasta."""
    for item in items:
        item.add_marker(pytest.mark.unit)
