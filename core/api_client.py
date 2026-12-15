import json
import math
import time
from types import TracebackType
from typing import Any, Self

import allure
import requests
from requests import Response

from config.settings import settings
from core.logger import get_logger

logger = get_logger(__name__)

SENSITIVE_FIELDS = {
    "password",
    "senha",
    "token",
    "access_token",
    "refresh_token",
    "authorization",
    "secret",
    "client_secret",
    "api_key",
}


MAX_ATTACHMENT_SIZE = 10_000


def mask_sensitive_data(data: Any) -> Any:
    """Mascara campos sensíveis em estruturas de dados."""

    if isinstance(data, dict):
        return {
            key: (
                "***MASKED***"
                if isinstance(key, str) and key.lower() in SENSITIVE_FIELDS
                else mask_sensitive_data(value)
            )
            for key, value in data.items()
        }

    if isinstance(data, list):
        return [mask_sensitive_data(item) for item in data]

    return data


class APIClient:
    """Cliente HTTP reutilizável para testes de API."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: int | float | None = None,
    ) -> None:
        self.base_url = (base_url or settings.API_BASE_URL).rstrip("/")

        if timeout is not None:
            if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
                raise TypeError("Timeout must be a number")

            if not math.isfinite(timeout) or timeout <= 0:
                raise ValueError("Timeout must be a finite number greater than zero")

        self.timeout = timeout if timeout is not None else settings.DEFAULT_TIMEOUT / 1000

        self.session = requests.Session()

        self.session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )

    def request(
        self,
        method: str,
        endpoint: str,
        **kwargs: Any,
    ) -> Response:
        """Executa uma requisição HTTP."""

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        kwargs.setdefault("timeout", self.timeout)

        logger.info(
            "Enviando requisição %s para %s",
            method.upper(),
            url,
        )

        try:
            inicio = time.perf_counter()

            response = self.session.request(
                method=method.upper(),
                url=url,
                **kwargs,
            )

            duracao = (time.perf_counter() - inicio) * 1000

            evidencia = (
                f"Método: {method.upper()}\n"
                f"URL: {url}\n"
                f"Status HTTP: {response.status_code}\n"
                f"Tempo de resposta: {duracao:.2f} ms\n"
                f"Content-Type: {response.headers.get('Content-Type', 'Não informado')}"
            )

            allure.attach(
                evidencia,
                name="Detalhes da requisição HTTP",
                attachment_type=allure.attachment_type.TEXT,
            )

            try:
                corpo_resposta = mask_sensitive_data(response.json())

                corpo_json = json.dumps(
                    corpo_resposta,
                    indent=4,
                    ensure_ascii=False,
                )

                tamanho_bytes = len(corpo_json.encode("utf-8"))

                if tamanho_bytes <= MAX_ATTACHMENT_SIZE:
                    allure.attach(
                        corpo_json,
                        name="Corpo da resposta HTTP",
                        attachment_type=allure.attachment_type.JSON,
                    )
                else:
                    aviso = (
                        "Corpo da resposta omitido do relatório Allure.\n"
                        f"Tamanho original: {tamanho_bytes} bytes.\n"
                        f"Limite permitido: {MAX_ATTACHMENT_SIZE} bytes."
                    )

                    allure.attach(
                        aviso,
                        name="Corpo da resposta HTTP - Limite excedido",
                        attachment_type=allure.attachment_type.TEXT,
                    )

            except ValueError:
                logger.info("A resposta HTTP não contém um corpo JSON válido.")

            logger.info(
                "Resposta recebida: HTTP %s",
                response.status_code,
            )

            return response

        except requests.RequestException:
            logger.exception(
                "Erro ao executar requisição %s para %s",
                method.upper(),
                url,
            )
            raise

    def get(self, endpoint: str, **kwargs: Any) -> Response:
        return self.request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs: Any) -> Response:
        return self.request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs: Any) -> Response:
        return self.request("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs: Any) -> Response:
        return self.request("PATCH", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs: Any) -> Response:
        return self.request("DELETE", endpoint, **kwargs)

    def close(self) -> None:
        """Encerra a sessão HTTP."""

        self.session.close()
        logger.info("Sessão HTTP encerrada.")

    def __enter__(self) -> Self:
        """Permite utilizar o cliente com o gerenciador de contexto."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Encerra a sessão ao sair do gerenciador de contexto."""
        self.close()
