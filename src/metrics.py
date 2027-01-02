"""Pure business metrics for the cleaned sales DataFrame."""

from pathlib import Path

import pandas as pd

try:
    from src.preprocess import load_clean_data
except ModuleNotFoundError:
    from preprocess import load_clean_data


def receita_total(df: pd.DataFrame) -> float:
    """Return completed-order revenue, or 0.0 for an empty DataFrame."""
    concluded = df[df["status"] == "concluido"]
    if concluded.empty:
        return 0.0
    return float(concluded["receita"].sum())


def total_pedidos_concluidos(df: pd.DataFrame) -> int:
    """Return the number of unique completed pedido_id values."""
    concluded = df[df["status"] == "concluido"]
    if concluded.empty:
        return 0
    return int(concluded["pedido_id"].nunique())


def ticket_medio(df: pd.DataFrame) -> float:
    """Return completed revenue divided by unique completed orders."""
    total_orders = total_pedidos_concluidos(df)
    if total_orders == 0:
        return 0.0
    return receita_total(df) / total_orders


def clientes_unicos(df: pd.DataFrame) -> int:
    """Return the number of unique completed-order customer IDs."""
    concluded = df[df["status"] == "concluido"]
    if concluded.empty:
        return 0
    return int(concluded["cliente_id"].nunique())


def taxa_cancelamento(df: pd.DataFrame) -> float:
    """Return cancelled orders as a percentage of completed/cancelled orders."""
    eligible = df[df["status"].isin(["concluido", "cancelado"])]
    if eligible.empty:
        return 0.0
    cancelled = eligible[eligible["status"] == "cancelado"]
    return float(len(cancelled) / len(eligible) * 100)


def receita_mensal(df: pd.DataFrame) -> pd.DataFrame:
    """Return monthly completed revenue ordered chronologically."""
    concluded = df[df["status"] == "concluido"].copy()
    if concluded.empty:
        return pd.DataFrame(columns=["mes", "receita"])

    concluded["mes"] = concluded["data"].dt.to_period("M").astype("string")
    monthly = (
        concluded.groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
        .reset_index(drop=True)
    )
    return monthly


def filtrar_por_categoria(
    df: pd.DataFrame,
    categoria: str | None = None,
) -> pd.DataFrame:
    """Return rows for categoria, or a copy when categoria means no filter."""
    if categoria is None:
        return df.copy()

    normalized = str(categoria).strip().casefold()
    if normalized in {"", "todas", "geral", "null"}:
        return df.copy()

    return df[df["categoria"] == categoria].copy()


def receita_media_por_cliente(df: pd.DataFrame) -> float:
    """Return completed revenue divided by unique completed customers."""
    unique_customers = clientes_unicos(df)
    if unique_customers == 0:
        return 0.0
    return receita_total(df) / unique_customers


def main() -> None:
    df = load_clean_data(Path("data_processed/sales_clean.csv"))

    print("Métricas de negócio")
    print(f"Receita total: {receita_total(df):.2f}")
    print(f"Total de pedidos concluídos: {total_pedidos_concluidos(df)}")
    print(f"Ticket médio: {ticket_medio(df):.2f}")
    print(f"Clientes únicos: {clientes_unicos(df)}")
    print(f"Taxa de cancelamento: {taxa_cancelamento(df):.2f}%")
    print(f"Receita média por cliente: {receita_media_por_cliente(df):.2f}")
    print("Receita mensal:")
    print(receita_mensal(df).to_string(index=False))
    print("Categorias disponíveis:")
    print(", ".join(sorted(df["categoria"].dropna().unique().tolist())))


if __name__ == "__main__":
    main()
