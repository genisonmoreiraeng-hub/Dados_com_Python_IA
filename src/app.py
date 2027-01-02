"""Streamlit dashboard for the Data Pilot sales data."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.metrics import (
    clientes_unicos,
    filtrar_por_categoria,
    receita_media_por_cliente,
    receita_mensal,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    total_pedidos_concluidos,
)
from src.llm import get_openrouter_config
from src.preprocess import load_clean_data
from src.tools import responder_pergunta


def format_brl(valor: float) -> str:
    """Format a numeric value as Brazilian reais."""
    formatted = f"{valor:,.2f}"
    formatted = formatted.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


@st.cache_data
def carregar_dados() -> pd.DataFrame:
    """Load the cleaned sales data once per Streamlit process."""
    return load_clean_data(Path("data_processed/sales_clean.csv"))


def render_dashboard(df: pd.DataFrame) -> None:
    """Render the sales dashboard, filters, metrics, and monthly chart."""
    st.title("Dashboard de Vendas")

    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    categoria = st.sidebar.selectbox("Categoria", categorias)
    df_filtrado = filtrar_por_categoria(df, categoria)

    if df_filtrado.empty:
        st.warning("Nenhum dado disponível para a categoria selecionada.")
        st.stop()

    columns = st.columns(3)
    metric_values = [
        ("Receita Total", format_brl(receita_total(df_filtrado))),
        ("Pedidos Concluídos", total_pedidos_concluidos(df_filtrado)),
        ("Ticket Médio", format_brl(ticket_medio(df_filtrado))),
        ("Clientes Únicos", clientes_unicos(df_filtrado)),
        ("Taxa de Cancelamento", f"{taxa_cancelamento(df_filtrado):.2f}%"),
        (
            "Receita Média por Cliente",
            format_brl(receita_media_por_cliente(df_filtrado)),
        ),
    ]
    for index, (label, value) in enumerate(metric_values):
        columns[index % 3].metric(label, value)

    monthly = receita_mensal(df_filtrado)
    if monthly.empty:
        st.warning("Não há receita mensal concluída para exibir.")
        return

    figure = px.bar(
        monthly,
        x="mes",
        y="receita",
        title="Receita Mensal - Pedidos Concluídos",
        labels={"mes": "Mês", "receita": "Receita (R$)"},
        hover_data={"receita": ":,.2f"},
    )
    figure.update_traces(
        hovertemplate="Mês: %{x}<br>Receita: R$ %{y:,.2f}<extra></extra>"
    )
    st.plotly_chart(figure, use_container_width=True)


def main() -> None:
    """Configure and render the Streamlit application."""
    st.set_page_config(
        page_title="Data Pilot",
        page_icon="📊",
        layout="wide",
    )

    df = carregar_dados()
    opcao = st.sidebar.radio(
        "Menu",
        ["Dashboard de Vendas", "Chat com os Dados"],
    )

    if opcao == "Dashboard de Vendas":
        render_dashboard(df)
        return

    st.title("Chat com os Dados")
    api_key, _ = get_openrouter_config()
    if not api_key or api_key == "sua_chave_aqui":
        st.warning(
            "Configure OPENROUTER_API_KEY no arquivo .env para habilitar o chat."
        )
        return

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if st.sidebar.button("Limpar conversa"):
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:
        role = message["role"]
        if role in {"user", "assistant"}:
            with st.chat_message(role):
                st.markdown(message["content"])

    question = st.chat_input("Pergunte sobre os dados de vendas")
    if question:
        with st.chat_message("user"):
            st.markdown(question)

        history_for_model = [
            message
            for message in st.session_state.chat_history
            if message["role"] in {"user", "assistant"}
        ]
        with st.chat_message("assistant"):
            with st.spinner("Consultando as ferramentas de dados..."):
                answer, called_tools = responder_pergunta(
                    question,
                    df,
                    history_for_model,
                )
            st.markdown(answer)
            if called_tools:
                with st.expander("Ferramentas utilizadas"):
                    st.json(called_tools)

        st.session_state.chat_history.extend(
            [
                {"role": "user", "content": question},
                {"role": "assistant", "content": answer},
            ]
        )


if __name__ == "__main__":
    main()
