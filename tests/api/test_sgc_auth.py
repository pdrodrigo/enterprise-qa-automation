import allure
import pytest

from config.settings import settings
from core.api_client import APIClient

pytestmark = pytest.mark.integration


@allure.epic("Enterprise QA Automation")
@allure.feature("API Authentication")
@allure.story("Acesso à API autenticada")
@allure.severity(allure.severity_level.NORMAL)
@allure.description(
    "Valida o acesso à API utilizando uma sessão autenticada "
    "e verifica o retorno para uma execução inexistente."
)
@pytest.mark.api
def test_sgc_api_authentication(sgc_api_client):

    response = sgc_api_client.get(
        "/api/diagnostico-aghu/999999",
        allow_redirects=False,
    )

    assert response.status_code == 404
    assert response.headers["Content-Type"].startswith("application/json")

    payload = response.json()

    assert payload["erro"] == "Execução não encontrada"


@allure.epic("Enterprise QA Automation")
@allure.feature("API Authentication")
@allure.story("Login com senha incorreta")
@allure.severity(allure.severity_level.CRITICAL)
@allure.description(
    "Valida se o SGC-Auditoria rejeita uma tentativa de login com senha incorreta."
)
@pytest.mark.api
def test_sgc_login_invalid_password():

    with APIClient(base_url=settings.SGC_BASE_URL) as client:
        response = client.post(
            "/login",
            data={
                "usuario": settings.SGC_TEST_USER,
                "senha": "Senha_Incorreta_QA_2026",
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "text/html",
            },
            allow_redirects=False,
        )

    assert response.status_code == 200
    assert "Usuário ou senha inválidos." in response.text


@allure.epic("Enterprise QA Automation")
@allure.feature("API Authentication")
@allure.story("Login com usuário inexistente")
@allure.severity(allure.severity_level.NORMAL)
@allure.description(
    "Valida se o SGC-Auditoria rejeita uma tentativa de login "
    "com um usuário que não existe."
)
@pytest.mark.api
def test_sgc_login_nonexistent_user():

    with APIClient(base_url=settings.SGC_BASE_URL) as client:
        response = client.post(
            "/login",
            data={
                "usuario": "usuario_inexistente_qa_2026",
                "senha": "Senha_Qualquer_QA_2026",
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "text/html",
            },
            allow_redirects=False,
        )

    assert response.status_code == 200
    assert "Usuário ou senha inválidos." in response.text


@allure.epic("Enterprise QA Automation")
@allure.feature("API Authentication")
@allure.story("Bloqueio de acesso não autenticado")
@allure.severity(allure.severity_level.CRITICAL)
@allure.description(
    "Valida se o SGC-Auditoria bloqueia o acesso a uma rota protegida "
    "quando não existe uma sessão autenticada."
)
@pytest.mark.api
def test_sgc_access_without_authentication():

    with APIClient(base_url=settings.SGC_BASE_URL) as client:
        response = client.get(
            "/api/diagnostico-aghu/999999",
            allow_redirects=False,
        )

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


@allure.epic("Enterprise QA Automation")
@allure.feature("API Authentication")
@allure.story("Criação de sessão")
@allure.severity(allure.severity_level.NORMAL)
@allure.description(
    "Valida se o processo de autenticação gera um cookie de sessão."
)
@pytest.mark.api
def test_sgc_session_cookie_after_login(sgc_api_client):

    cookies = sgc_api_client.session.cookies

    assert len(cookies) > 0

    session_cookie = cookies.get("session")

    assert session_cookie is not None


@allure.epic("Enterprise QA Automation")
@allure.feature("API Authentication")
@allure.story("Encerramento de sessão")
@allure.severity(allure.severity_level.CRITICAL)
@allure.description(
    "Valida se o logout encerra a sessão e bloqueia novos acessos "
    "às rotas protegidas."
)
@pytest.mark.api
def test_sgc_logout_invalidates_session(sgc_api_client):

    logout_response = sgc_api_client.post(
        "/logout",
        allow_redirects=False,
    )

    assert logout_response.status_code == 302
    assert "/login" in logout_response.headers["Location"]

    protected_response = sgc_api_client.get(
        "/api/diagnostico-aghu/999999",
        allow_redirects=False,
    )

    assert protected_response.status_code == 302
    assert "/login" in protected_response.headers["Location"]


@allure.epic("Enterprise QA Automation")
@allure.feature("API Authentication")
@allure.story("Atributos de segurança da sessão")
@allure.severity(allure.severity_level.NORMAL)
@allure.description(
    "Valida se o cookie de sessão possui os atributos HttpOnly e SameSite Lax."
)
@pytest.mark.api
def test_sgc_session_cookie_security_attributes(sgc_api_client):

    cookie = next(
        cookie
        for cookie in sgc_api_client.session.cookies
        if cookie.name == "session"
    )

    assert cookie.has_nonstandard_attr("HttpOnly")
    assert cookie.get_nonstandard_attr("SameSite") == "Lax"
