import os

import allure
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.integration


@allure.epic("SGC-Auditoria")
@allure.feature("Autenticação")
@allure.story("Tela de login")
@allure.title("Validar elementos da tela de login do SGC-Auditoria")
@allure.severity(allure.severity_level.CRITICAL)
def test_sgc_login_page(browser_page):
    base_url = os.getenv(
        "SGC_BASE_URL",
        "http://localhost:5001",
    )

    with allure.step("Acessar a página de login"):
        browser_page.goto(f"{base_url}/login")
        expect(browser_page).to_have_title("Acesso | SGC-Auditoria")

    with allure.step("Validar identificação da aplicação"):
        expect(
            browser_page.get_by_role(
                "heading",
                name="SGC-Auditoria",
            )
        ).to_be_visible()

    with allure.step("Validar campo de usuário"):
        expect(browser_page.locator("#usuario")).to_be_visible()

    with allure.step("Validar campo de senha"):
        campo_senha = browser_page.locator("#senha")

        expect(campo_senha).to_be_visible()
        expect(campo_senha).to_have_attribute(
            "type",
            "password",
        )

    with allure.step("Validar botão de acesso"):
        expect(
            browser_page.get_by_role(
                "button",
                name="Entrar",
            )
        ).to_be_visible()

    with allure.step("Capturar evidência visual da tela de login"):
        screenshot = browser_page.screenshot(
            full_page=True,
        )

        allure.attach(
            screenshot,
            name="Evidência - Tela de Login SGC-Auditoria",
            attachment_type=allure.attachment_type.PNG,
        )


@allure.epic("SGC-Auditoria")
@allure.feature("Autenticação")
@allure.story("Login válido")
@allure.title("Realizar login com credenciais válidas")
@allure.severity(allure.severity_level.CRITICAL)
def test_sgc_login_valid(browser_page):
    base_url = os.getenv(
        "SGC_BASE_URL",
        "http://localhost:5001",
    )

    usuario = "qa_automation"
    senha = os.getenv("SGC_TEST_PASSWORD")

    assert senha, "A variável SGC_TEST_PASSWORD não foi configurada."

    with allure.step("Acessar a página de login"):
        browser_page.goto(f"{base_url}/login")

    with allure.step("Preencher as credenciais"):
        browser_page.locator("#usuario").fill(usuario)
        browser_page.locator("#senha").fill(senha)

    with allure.step("Submeter o formulário"):
        browser_page.get_by_role(
            "button",
            name="Entrar",
        ).click()

    with allure.step("Validar redirecionamento para o dashboard"):
        expect(browser_page).to_have_url(f"{base_url}/")

    with allure.step("Confirmar acesso autenticado"):
        expect(
            browser_page.get_by_role(
                "heading",
                name="Dashboard",
            )
        ).to_be_visible()

    with allure.step("Capturar evidência do login realizado"):
        screenshot = browser_page.screenshot(
            full_page=True,
        )

        allure.attach(
            screenshot,
            name="Evidência - Login válido",
            attachment_type=allure.attachment_type.PNG,
        )


@allure.epic("SGC-Auditoria")
@allure.feature("Autenticação")
@allure.story("Login inválido")
@allure.title("Impedir login com senha incorreta")
@allure.severity(allure.severity_level.CRITICAL)
def test_sgc_login_invalid(browser_page):
    base_url = os.getenv(
        "SGC_BASE_URL",
        "http://localhost:5001",
    )

    with allure.step("Acessar a página de login"):
        browser_page.goto(f"{base_url}/login")

    with allure.step("Informar credenciais inválidas"):
        browser_page.locator("#usuario").fill("qa_automation")
        browser_page.locator("#senha").fill("SenhaIncorreta123!")

    with allure.step("Submeter o formulário"):
        browser_page.get_by_role(
            "button",
            name="Entrar",
        ).click()

    with allure.step("Validar permanência na tela de login"):
        expect(browser_page).to_have_url(f"{base_url}/login")

    with allure.step("Validar mensagem de erro"):
        expect(browser_page.get_by_text("Usuário ou senha inválidos.")).to_be_visible()


@allure.epic("SGC-Auditoria")
@allure.feature("Autenticação")
@allure.story("Logout")
@allure.title("Encerrar sessão e bloquear novo acesso ao dashboard")
@allure.severity(allure.severity_level.CRITICAL)
def test_sgc_logout(browser_page):
    base_url = os.getenv(
        "SGC_BASE_URL",
        "http://localhost:5001",
    )

    usuario = "qa_automation"
    senha = os.getenv("SGC_TEST_PASSWORD")

    assert senha, "A variável SGC_TEST_PASSWORD não foi configurada."

    with allure.step("Acessar a página de login"):
        browser_page.goto(f"{base_url}/login")

    with allure.step("Realizar autenticação"):
        browser_page.locator("#usuario").fill(usuario)
        browser_page.locator("#senha").fill(senha)
        browser_page.get_by_role(
            "button",
            name="Entrar",
        ).click()

    with allure.step("Confirmar acesso ao dashboard"):
        expect(browser_page).to_have_url(f"{base_url}/")
        expect(
            browser_page.get_by_role(
                "button",
                name="Sair",
            )
        ).to_be_visible()

    with allure.step("Encerrar a sessão"):
        browser_page.get_by_role(
            "button",
            name="Sair",
        ).click()

    with allure.step("Validar redirecionamento para login"):
        expect(browser_page).to_have_url(f"{base_url}/login")

    with allure.step("Tentar acessar dashboard sem autenticação"):
        browser_page.goto(f"{base_url}/")

        assert browser_page.url.startswith(f"{base_url}/login")

        expect(browser_page.locator("#usuario")).to_be_visible()
