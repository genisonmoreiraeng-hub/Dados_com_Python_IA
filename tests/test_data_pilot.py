"""Automated tests for Data Pilot stages 1 through 5."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src import metrics
from src.llm import PLACEHOLDER_API_KEY, send_chat_completion
from src.preprocess import load_clean_data, preprocess
from src.tools import execute_tool


class DataPilotTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.df = pd.DataFrame(
            {
                "pedido_id": ["P1", "P2", "P3"],
                "data": pd.to_datetime(["2025-01-01", "2025-01-15", "2025-02-01"]),
                "produto": ["A", "B", "C"],
                "categoria": ["X", "Y", "X"],
                "cliente_id": ["C1", "C1", "C2"],
                "cidade": ["A", "B", "C"],
                "canal": ["site", "loja", "site"],
                "quantidade": [1, 2, 1],
                "preco_unitario": [10.0, 20.0, 30.0],
                "status": ["concluido", "cancelado", "concluido"],
                "receita": [10.0, 40.0, 30.0],
            }
        )

    def test_preprocess_schema_status_revenue_duplicates_and_loading(self) -> None:
        raw = pd.DataFrame(
            {
                "pedido_id": ["P1", "P1", "P2"],
                "data": ["2025-01-01", "2025-01-01", "2025-01-02"],
                "produto": ["A", "A", "B"],
                "categoria": ["X", "X", "Y"],
                "cliente_id": ["C1", "C1", "C2"],
                "cidade": ["A", "A", "B"],
                "canal": ["site", "site", "loja"],
                "quantidade": [1, 1, 2],
                "preco_unitario": [10.0, 10.0, 20.0],
                "status": [" Concluido ", " Concluido ", " CANCELADO "],
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "sales.csv"
            output = root / "sales_clean.csv"
            raw.to_csv(source, index=False)

            processed, summary = preprocess(source, output)
            loaded = load_clean_data(output)

            self.assertEqual(set(processed["status"]), {"concluido", "cancelado"})
            self.assertIn("receita", processed.columns)
            self.assertEqual(summary["duplicate_count"], 1)
            self.assertEqual(len(processed), 2)
            self.assertEqual(loaded["status"].tolist(), ["concluido", "cancelado"])
            self.assertTrue(pd.api.types.is_datetime64_any_dtype(loaded["data"]))
            self.assertEqual(loaded["receita"].tolist(), [10.0, 40.0])

    def test_preprocess_rejects_missing_required_columns(self) -> None:
        raw = pd.DataFrame({"pedido_id": ["P1"]})
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "sales.csv"
            output = root / "sales_clean.csv"
            raw.to_csv(source, index=False)
            with self.assertRaises(ValueError):
                preprocess(source, output)

    def test_metrics_functions(self) -> None:
        self.assertEqual(metrics.receita_total(self.df), 40.0)
        self.assertEqual(metrics.total_pedidos_concluidos(self.df), 2)
        self.assertEqual(metrics.ticket_medio(self.df), 20.0)
        self.assertEqual(metrics.clientes_unicos(self.df), 2)
        self.assertEqual(metrics.taxa_cancelamento(self.df), 33.33333333333333)
        self.assertEqual(
            metrics.receita_mensal(self.df).to_dict("records"),
            [
                {"mes": "2025-01", "receita": 10.0},
                {"mes": "2025-02", "receita": 30.0},
            ],
        )
        self.assertEqual(
            metrics.filtrar_por_categoria(self.df, "X")["pedido_id"].tolist(),
            ["P1", "P3"],
        )
        self.assertTrue(
            metrics.filtrar_por_categoria(self.df, "Ausente").empty
        )
        self.assertEqual(metrics.receita_media_por_cliente(self.df), 20.0)

    def test_metric_empty_behavior(self) -> None:
        empty = self.df.iloc[0:0]
        self.assertEqual(metrics.receita_total(empty), 0.0)
        self.assertEqual(metrics.total_pedidos_concluidos(empty), 0)
        self.assertEqual(metrics.ticket_medio(empty), 0.0)
        self.assertEqual(metrics.clientes_unicos(empty), 0)
        self.assertEqual(metrics.taxa_cancelamento(empty), 0.0)
        self.assertEqual(metrics.receita_media_por_cliente(empty), 0.0)

    def test_tools_match_metrics_and_validate_inputs(self) -> None:
        cases = {
            "obter_receita_total": metrics.receita_total(self.df),
            "obter_pedidos_concluidos": metrics.total_pedidos_concluidos(self.df),
            "obter_ticket_medio": metrics.ticket_medio(self.df),
            "obter_clientes_unicos": metrics.clientes_unicos(self.df),
            "obter_taxa_cancelamento": metrics.taxa_cancelamento(self.df),
            "obter_receita_media_por_cliente": metrics.receita_media_por_cliente(
                self.df
            ),
        }
        for tool_name, expected in cases.items():
            with self.subTest(tool_name=tool_name):
                response = execute_tool(tool_name, {}, self.df)
                self.assertIsNone(response["erro"])
                self.assertEqual(response["resultado"], expected)

        forbidden = execute_tool("desconhecida", {}, self.df)
        self.assertIsNotNone(forbidden["erro"])
        malformed = execute_tool("obter_receita_total", "{", self.df)
        self.assertIsNotNone(malformed["erro"])
        invalid = execute_tool(
            "obter_receita_por_periodo",
            {"data_inicio": "data-invalida", "data_fim": "2025-02-01"},
            self.df,
        )
        self.assertIsNotNone(invalid["erro"])

    def test_llm_missing_or_placeholder_key_fails_clearly(self) -> None:
        for api_key in (None, PLACEHOLDER_API_KEY):
            with self.subTest(api_key=api_key):
                with patch.dict(
                    "os.environ",
                    {"OPENROUTER_API_KEY": api_key or ""},
                    clear=False,
                ):
                    with self.assertRaisesRegex(RuntimeError, "OPENROUTER_API_KEY"):
                        send_chat_completion([{"role": "user", "content": "teste"}])


if __name__ == "__main__":
    unittest.main()
