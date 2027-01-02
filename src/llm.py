"""OpenRouter chat-completion integration using the OpenAI-compatible API."""

import os
from typing import Any

from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    PermissionDeniedError,
    RateLimitError,
)


load_dotenv()

DEFAULT_MODEL = "openrouter/free"
PLACEHOLDER_API_KEY = "sua_chave_aqui"


def get_openrouter_config() -> tuple[str | None, str]:
    """Return the configured API key and model without exposing the key."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL") or DEFAULT_MODEL
    return api_key, model


def send_chat_completion(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
    tool_choice: str | dict[str, Any] = "auto",
    timeout: float = 30,
) -> Any:
    """Send a chat completion request and return the OpenAI response."""
    api_key, model = get_openrouter_config()
    if not api_key or api_key == PLACEHOLDER_API_KEY:
        raise RuntimeError(
            "OPENROUTER_API_KEY não está configurada. "
            "Configure uma chave válida no arquivo .env."
        )

    client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        timeout=timeout,
    )
    request: dict[str, Any] = {
        "model": model,
        "messages": messages,
    }
    if tools is not None:
        request["tools"] = tools
        request["tool_choice"] = tool_choice

    try:
        return client.chat.completions.create(**request)
    except AuthenticationError as exc:
        raise RuntimeError(
            "Falha de autenticação no OpenRouter (401). "
            "Verifique a chave configurada no arquivo .env."
        ) from exc
    except PermissionDeniedError as exc:
        raise RuntimeError(
            "Acesso negado pelo OpenRouter. Verifique as permissões da chave."
        ) from exc
    except RateLimitError as exc:
        raise RuntimeError(
            "Limite de requisições do OpenRouter atingido (429). "
            "Tente novamente mais tarde."
        ) from exc
    except APITimeoutError as exc:
        raise RuntimeError(
            "Tempo esgotado ao aguardar resposta do OpenRouter."
        ) from exc
    except APIConnectionError as exc:
        raise RuntimeError(
            "Não foi possível conectar ao OpenRouter. "
            "Verifique sua conexão com a internet."
        ) from exc
    except Exception as exc:
        raise RuntimeError(
            "O OpenRouter retornou um erro ao processar a solicitação."
        ) from exc


def main() -> None:
    """Print only non-sensitive OpenRouter configuration status."""
    api_key, model = get_openrouter_config()
    key_exists = bool(api_key and api_key != PLACEHOLDER_API_KEY)
    print(f"Modelo configurado: {model}")
    print(f"Chave configurada: {'Sim' if key_exists else 'Não'}")


if __name__ == "__main__":
    main()
