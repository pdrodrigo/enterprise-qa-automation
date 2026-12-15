
import allure
import pytest


@pytest.mark.demo
@allure.feature("Demonstração de falhas")
@allure.story("Validação de resposta HTTP")
def test_demo_identificar_falha_http():
    status_esperado = 200
    status_obtido = 404

    with allure.step("Simular resposta da API"):
        allure.attach(
            f"Status HTTP recebido: {status_obtido}",
            name="Resposta HTTP",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("Validar se o status HTTP está correto"):
        allure.attach(
            f"Status esperado: {status_esperado}\n"
            f"Status obtido: {status_obtido}",
            name="Detalhes da validação",
            attachment_type=allure.attachment_type.TEXT,
        )

        assert status_obtido == status_esperado, (
            f"Falha na validação HTTP: "
            f"esperado {status_esperado}, "
            f"mas recebido {status_obtido}"
        )

