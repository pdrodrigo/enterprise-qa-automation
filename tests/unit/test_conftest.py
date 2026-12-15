from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

# Carrega especificamente o conftest.py da pasta tests.
root_conftest_path = Path(__file__).resolve().parent.parent / "conftest.py"

spec = spec_from_file_location(
    "root_conftest",
    root_conftest_path,
)

assert spec is not None
assert spec.loader is not None

conftest = module_from_spec(spec)
spec.loader.exec_module(conftest)


def test_should_skip_metadata_generation_on_xdist_worker(monkeypatch):
    monkeypatch.setattr(
        conftest,
        "generate_environment_file",
        lambda: pytest.fail("Environment file should not be generated"),
    )

    monkeypatch.setattr(
        conftest,
        "generate_executor_file",
        lambda: pytest.fail("Executor file should not be generated"),
    )

    session = SimpleNamespace(config=SimpleNamespace(workerinput={}))

    conftest.pytest_sessionstart(session)


def test_should_capture_and_attach_screenshot_when_test_fails(
    tmp_path,
    monkeypatch,
):
    # Simula o navegador e sua página.
    page = Mock()
    page.is_closed.return_value = False
    manager = Mock()
    manager.start.return_value = page

    monkeypatch.setattr(
        conftest,
        "BrowserManager",
        lambda: manager,
    )

    # Redireciona os screenshots para um diretório temporário.
    monkeypatch.setattr(conftest, "BASE_DIR", tmp_path)

    # Simula um teste que falhou.
    request = SimpleNamespace(
        node=SimpleNamespace(
            rep_call=SimpleNamespace(
                failed=True,
                passed=False,
            ),
            nodeid="tests/ui/test_example.py::test_login",
            name="test_login",
        )
    )

    # Substitui o anexo do Allure por um mock.
    attach_file = Mock()
    monkeypatch.setattr(
        conftest.allure.attach,
        "file",
        attach_file,
    )

    # Executa manualmente a fixture como um gerador.
    fixture = conftest.browser_page.__wrapped__(request)

    returned_page = next(fixture)

    assert returned_page is page

    # Finaliza a fixture e executa o código após o yield.
    list(fixture)

    # Verifica a captura do screenshot.
    page.screenshot.assert_called_once()

    screenshot_arguments = page.screenshot.call_args.kwargs

    assert screenshot_arguments["full_page"] is True
    assert screenshot_arguments["path"].endswith("test_login.png")

    # Verifica o anexo ao Allure.
    attach_file.assert_called_once()

    attachment_arguments = attach_file.call_args.kwargs

    assert attachment_arguments["name"] == "Screenshot - Reprovado - test_login"

    # Verifica se o navegador foi encerrado.
    manager.stop.assert_called_once()


def test_should_not_capture_screenshot_when_test_passes(
    monkeypatch,
):
    page = Mock()
    page.is_closed.return_value = False
    manager = Mock()
    manager.start.return_value = page

    monkeypatch.setattr(
        conftest,
        "BrowserManager",
        lambda: manager,
    )

    request = SimpleNamespace(
        node=SimpleNamespace(
            rep_call=SimpleNamespace(
                failed=False,
                passed=True,
            ),
            nodeid="tests/ui/test_example.py::test_login",
            name="test_login",
        )
    )

    attach_file = Mock()
    monkeypatch.setattr(
        conftest.allure.attach,
        "file",
        attach_file,
    )

    fixture = conftest.browser_page.__wrapped__(request)

    returned_page = next(fixture)

    assert returned_page is page

    list(fixture)

    page.screenshot.assert_called_once()
    attach_file.assert_called_once()

    attachment_arguments = attach_file.call_args.kwargs

    assert attachment_arguments["name"] == (
    "Screenshot - Aprovado - test_login"
    )

    manager.stop.assert_called_once()


def test_should_close_browser_when_screenshot_capture_fails(
    monkeypatch,
):
    page = Mock()
    page.is_closed.return_value = False
    page.screenshot.side_effect = RuntimeError("Screenshot capture failed")

    manager = Mock()
    manager.start.return_value = page

    monkeypatch.setattr(
        conftest,
        "BrowserManager",
        lambda: manager,
    )

    request = SimpleNamespace(
        node=SimpleNamespace(
            rep_call=SimpleNamespace(failed=True),
            nodeid="tests/ui/test_example.py::test_login",
            name="test_login",
        )
    )

    logger_exception = Mock()
    monkeypatch.setattr(
        conftest.logger,
        "exception",
        logger_exception,
    )

    fixture = conftest.browser_page.__wrapped__(request)

    next(fixture)
    list(fixture)

    page.screenshot.assert_called_once()
    logger_exception.assert_called_once()
    manager.stop.assert_called_once()
