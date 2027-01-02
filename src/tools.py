"""Tool definitions and execution for the Data Pilot chat."""

import json
from typing import Any

import pandas as pd

from src.llm import send_chat_completion
from src.metrics import (
    clientes_unicos,
    filtrar_por_categoria,
    receita_media_por_cliente,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    total_pedidos_concluidos,
)


def _tool_schema(
    name: str,
    description: str,
    properties: dict[str, Any],
    required: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required or [],
            },
        },
    }


_category_property = {
    "categoria": {
        "type": ["string", "null"],
        "description": "Categoria opcional; use null ou Todas para todas.",
    }
}

TOOLS_SCHEMA = [
    _tool_schema(
        "obter_receita_total",
        "Calcula a receita total dos pedidos concluídos.",
        _category_property,
    ),
    _tool_schema(
        "obter_pedidos_concluidos",
        "Conta pedidos únicos concluídos.",
        _category_property,
    ),
    _tool_schema(
        "obter_ticket_medio",
        "Calcula receita total dividida por pedidos concluídos únicos.",
        _category_property,
    ),
    _tool_schema(
        "obter_clientes_unicos",
        "Conta clientes únicos com pedidos concluídos.",
        _category_property,
    ),
    _tool_schema(
        "obter_taxa_cancelamento",
        "Calcula a taxa percentual de cancelamentos.",
        _category_property,
    ),
    _tool_schema(
        "obter_receita_media_por_cliente",
        "Calcula receita concluída dividida por clientes únicos.",
        _category_property,
    ),
    _tool_schema(
        "obter_receita_por_periodo",
        "Calcula receita concluída entre duas datas inclusivas.",
        {
            "data_inicio": {
                "type": "string",
                "description": "Data inicial no formato YYYY-MM-DD.",
            },
            "data_fim": {
                "type": "string",
                "description": "Data final no formato YYYY-MM-DD.",
            },
            "categoria": _category_property["categoria"],
        },
        ["data_inicio", "data_fim"],
    ),
    _tool_schema(
        "listar_categorias",
        "Lista as categorias únicas disponíveis.",
        {},
    ),
]


def _parse_arguments(arguments: Any) -> dict[str, Any]:
    if isinstance(arguments, dict):
        return arguments
    if isinstance(arguments, str):
        try:
            parsed = json.loads(arguments)
        except json.JSONDecodeError as exc:
            raise ValueError("Argumentos JSON malformados.") from exc
        if not isinstance(parsed, dict):
            raise ValueError("Argumentos devem formar um objeto JSON.")
        return parsed
    raise ValueError("Argumentos inválidos.")


def _category(df: pd.DataFrame, arguments: dict[str, Any]) -> pd.DataFrame:
    category = arguments.get("categoria")
    if category is not None and not isinstance(category, str):
        raise ValueError("categoria deve ser texto ou null.")
    return filtrar_por_categoria(df, category)


def _period(df: pd.DataFrame, arguments: dict[str, Any]) -> pd.DataFrame:
    start = arguments.get("data_inicio")
    end = arguments.get("data_fim")
    if not isinstance(start, str) or not isinstance(end, str):
        raise ValueError("data_inicio e data_fim são obrigatórias.")
    start_date = pd.to_datetime(start, format="%Y-%m-%d", errors="coerce")
    end_date = pd.to_datetime(end, format="%Y-%m-%d", errors="coerce")
    if pd.isna(start_date) or pd.isna(end_date):
        raise ValueError("Datas devem estar no formato YYYY-MM-DD.")
    if start_date > end_date:
        raise ValueError("data_inicio não pode ser posterior a data_fim.")

    filtered = _category(df, arguments)
    return filtered[
        (filtered["data"] >= start_date)
        & (filtered["data"] <= end_date)
    ].copy()


def execute_tool(
    tool_name: str,
    arguments: dict[str, Any],
    df: pd.DataFrame,
) -> dict[str, Any]:
    """Execute an explicitly allowlisted tool and return a structured result."""
    try:
        parsed = _parse_arguments(arguments)
    except ValueError as exc:
        return {"erro": str(exc), "resultado": None}

    allowed: dict[str, Any] = {
        "obter_receita_total": lambda args: receita_total(_category(df, args)),
        "obter_pedidos_concluidos": lambda args: total_pedidos_concluidos(
            _category(df, args)
        ),
        "obter_ticket_medio": lambda args: ticket_medio(_category(df, args)),
        "obter_clientes_unicos": lambda args: clientes_unicos(
            _category(df, args)
        ),
        "obter_taxa_cancelamento": lambda args: taxa_cancelamento(
            _category(df, args)
        ),
        "obter_receita_media_por_cliente": lambda args: receita_media_por_cliente(
            _category(df, args)
        ),
        "obter_receita_por_periodo": lambda args: receita_total(
            _period(df, args)
        ),
        "listar_categorias": lambda args: sorted(
            df["categoria"].dropna().astype(str).unique().tolist()
        ),
    }

    if tool_name not in allowed:
        return {"erro": f"Ferramenta não permitida: {tool_name}", "resultado": None}

    try:
        result = allowed[tool_name](parsed)
        return {"erro": None, "resultado": result}
    except (KeyError, TypeError, ValueError) as exc:
        return {"erro": f"Argumentos inválidos: {exc}", "resultado": None}


SYSTEM_PROMPT = (
    "Você é o assistente do Data Pilot. Todos os cálculos devem ser feitos "
    "exclusivamente pelas ferramentas Python disponíveis. Nunca invente, "
    "estime ou arredonde incorretamente números. Use o resultado exato das "
    "ferramentas e responda em português. Se a pergunta não puder ser "
    "respondida pelas ferramentas disponíveis, explique claramente essa "
    "limitação."
)


def responder_pergunta(
    pergunta: str,
    df: pd.DataFrame,
    historico: list[dict] | None = None,
) -> tuple[str, list[dict]]:
    """Answer a question through tool calling and return tool-call audit entries."""
    history = (historico or [])[-6:]
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *history,
        {"role": "user", "content": pergunta},
    ]
    called_tools: list[dict] = []

    try:
        first_response = send_chat_completion(
            messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
        )
        choice = first_response.choices[0]
        assistant_message = choice.message
        tool_calls = getattr(assistant_message, "tool_calls", None) or []

        if not tool_calls:
            content = getattr(assistant_message, "content", None)
            if not content:
                return "Não recebi uma resposta válida do modelo.", called_tools
            return str(content), called_tools

        messages.append(assistant_message.model_dump())
        for call in tool_calls:
            arguments: dict[str, Any] = {}
            try:
                function = call.function
                tool_name = function.name
                arguments = json.loads(function.arguments or "{}")
                result = execute_tool(tool_name, arguments, df)
            except (AttributeError, json.JSONDecodeError, TypeError) as exc:
                result = {"erro": f"Chamada malformada: {exc}", "resultado": None}
                tool_name = getattr(getattr(call, "function", None), "name", "desconhecida")

            called_tools.append(
                {
                    "name": tool_name,
                    "arguments": arguments,
                    "result": result,
                }
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

        final_response = send_chat_completion(messages)
        final_choice = final_response.choices[0]
        content = getattr(final_choice.message, "content", None)
        if not content:
            return "Não recebi uma resposta válida do modelo.", called_tools
        return str(content), called_tools
    except RuntimeError as exc:
        return str(exc), called_tools
    except (AttributeError, IndexError, KeyError, TypeError) as exc:
        return f"Resposta inválida recebida do modelo: {exc}", called_tools
