from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = [
    "pedido_id",
    "data",
    "produto",
    "categoria",
    "cliente_id",
    "cidade",
    "canal",
    "quantidade",
    "preco_unitario",
    "status",
]
CRITICAL_COLUMNS = ["pedido_id", "data", "quantidade", "preco_unitario", "status"]
VALID_STATUSES = {"concluido", "cancelado"}


def load_clean_data(path: str | Path = "data_processed/sales_clean.csv") -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", decimal=",")
    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
    return df


def preprocess(
    source_path: str | Path = "data/sales.csv",
    output_path: str | Path = "data_processed/sales_clean.csv",
) -> tuple[pd.DataFrame, dict[str, int]]:
    df = pd.read_csv(source_path, sep=",")
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(
            "Colunas obrigatórias ausentes: " + ", ".join(missing_columns)
        )

    total_rows = len(df)
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce")
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce")
    df["status"] = df["status"].astype("string").str.strip().str.lower()

    null_count = int(df[CRITICAL_COLUMNS].isna().sum().sum())
    invalid_status_mask = ~df["status"].isin(VALID_STATUSES)
    invalid_status_count = int(invalid_status_mask.sum())

    df = df.dropna(subset=CRITICAL_COLUMNS).copy()
    df = df[df["status"].isin(VALID_STATUSES)].copy()
    df = df[
        (df["quantidade"] > 0)
        & (df["preco_unitario"] > 0)
    ].copy()

    df["receita"] = df["quantidade"] * df["preco_unitario"]

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, sep=";", decimal=",", index=False, encoding="utf-8-sig")

    summary = {
        "total_rows": total_rows,
        "duplicate_count": duplicate_count,
        "null_count": null_count,
        "invalid_status_count": invalid_status_count,
        "removed_rows": total_rows - len(df),
    }
    return df, summary


def main() -> None:
    df, summary = preprocess()
    status_counts = df["status"].value_counts()
    concluded_revenue = df.loc[df["status"] == "concluido", "receita"].sum()

    print("Resumo da preparação dos dados")
    print(f"Total de linhas lidas: {summary['total_rows']}")
    print(f"Linhas salvas: {len(df)}")
    print(f"Valores nulos críticos encontrados: {summary['null_count']}")
    print(f"Linhas duplicadas completas encontradas: {summary['duplicate_count']}")
    print(f"Linhas removidas no total: {summary['removed_rows']}")
    print(f"Status inválidos encontrados/removidos: {summary['invalid_status_count']}")
    print("Contagem final por status:")
    print(status_counts.to_string())
    print(f"Soma da receita dos pedidos concluídos: {concluded_revenue:.2f}")
    print("Primeiras 5 linhas do DataFrame tratado:")
    print(df.head(5).to_string(index=False))


if __name__ == "__main__":
    main()
