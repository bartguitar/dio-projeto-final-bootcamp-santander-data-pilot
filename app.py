import hashlib
import io
import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from src.agente import ask_agent
from src.analise import clean_data, create_charts, summarize

load_dotenv()

st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot — Painel e Chat de Dados")
st.caption("Demonstração educacional • use somente dados fictícios")

uploaded_file = st.file_uploader("CSV no formato da aula", type="csv")
content = (
    uploaded_file.getvalue()
    if uploaded_file
    else Path(__file__).with_name("transacoes.csv").read_bytes()
)

try:
    df = clean_data(pd.read_csv(io.BytesIO(content)))
    if df.empty or not {"tipo", "cliente_id"}.issubset(df.columns):
        raise ValueError("Dados vazios ou colunas ausentes.")
except (ValueError, KeyError, AttributeError, pd.errors.ParserError) as e:
    st.error(f"CSV incompatível: {e}")
    st.stop()

menu = st.sidebar.radio(
    "Navegação",
    ["📊 Painel de Vendas", "💬 Conversa com os Dados"],
)

if menu == "📊 Painel de Vendas":
    categorias = ["Todas"] + sorted(df["categoria"].unique().tolist())
    categoria_selecionada = st.sidebar.selectbox("Filtrar por categoria", categorias)
    df_filtrado = (
        df if categoria_selecionada == "Todas" else df[df["categoria"] == categoria_selecionada]
    )

    summary = summarize(df_filtrado)
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Transações", summary["transacoes"])
    col2.metric("Clientes únicos", summary["clientes_unicos"])
    col3.metric("Volume (R$)", f"{summary['volume_brl']:,.2f}")
    col4.metric("Ticket médio (R$)", f"{summary['ticket_medio_brl']:,.2f}")
    col5.metric("Média por cliente (R$)", f"{summary['volume_medio_cliente_brl']:,.2f}")

    for fig in create_charts(df_filtrado):
        st.plotly_chart(fig, width="stretch")

else:
    st.subheader("Converse com os Dados")
    if not os.getenv("OPENROUTER_API_KEY"):
        st.info(
            "Configure sua `OPENROUTER_API_KEY` no arquivo `.env` "
            "(copiando de `.env.example`) para ativar o chat."
        )
        st.stop()

    dataset_id = hashlib.sha256(content).hexdigest()
    if st.session_state.get("dataset_id") != dataset_id:
        st.session_state.dataset_id = dataset_id
        st.session_state.history = []

    for message in st.session_state.history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    if question := st.chat_input("Ex: Quais categorias movimentaram mais dinheiro?"):
        st.session_state.history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            try:
                with st.spinner("Consultando os indicadores..."):
                    response = ask_agent(df, st.session_state.history)
                st.write(response)
                st.session_state.history.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Falha na consulta: {e}")
                st.session_state.history.pop()
