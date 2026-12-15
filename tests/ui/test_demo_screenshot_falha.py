
import allure
import pytest
from playwright.sync_api import Page


@pytest.mark.ui
@pytest.mark.demo
def test_demo_should_capture_screenshot_on_failure(
    browser_page: Page,
):
    with allure.step("Acessar a aplicação TodoMVC"):
        browser_page.goto("https://demo.playwright.dev/todomvc/")

    with allure.step("Validar título incorreto para simular uma falha"):
        titulo_obtido = browser_page.title()

        assert titulo_obtido == "Titulo Incorreto", (
            f"Título inesperado: {titulo_obtido}"
        )
