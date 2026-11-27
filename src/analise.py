import numpy as np
import pandas as pd
import plotly.express as px


def clean_data(df):
    """Limpa e padroniza o DataFrame bruto de transações."""
    df = df.copy()
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    df["categoria"] = df["categoria"].str.strip().str.capitalize().replace("", pd.NA)
    df = df.dropna(subset=["transacao_id", "data", "valor", "categoria"])
    valid_values = df["valor"].gt(0) & np.isfinite(df["valor"])
    df = df[valid_values].drop_duplicates(subset="transacao_id").copy()
    df["mes"] = df["data"].dt.strftime("%Y-%m")
    return df


def summarize(df):
    """Retorna o resumo geral: transações, clientes únicos, volume total, ticket médio e volume por cliente."""
    clientes_unicos = int(df["cliente_id"].nunique())
    volume_total = float(df["valor"].sum())
    volume_por_cliente = round(volume_total / clientes_unicos, 2) if clientes_unicos else 0.0
    return {
        "transacoes": len(df),
        "clientes_unicos": clientes_unicos,
        "volume_brl": round(volume_total, 2),
        "ticket_medio_brl": round(float(df["valor"].mean()), 2),
        "volume_medio_cliente_brl": volume_por_cliente,
    }


def by_category(df):
    """Retorna o volume total em R$ agrupado por categoria, do maior para o menor."""
    return df.groupby("categoria")["valor"].sum().sort_values(ascending=False).round(2)


def by_region(df):
    """Retorna o volume total em R$ agrupado por região, do maior para o menor."""
    return df.groupby("regiao")["valor"].sum().sort_values(ascending=False).round(2)


def filter_summary(df, regiao=None, data_inicio=None, data_fim=None):
    """Retorna o resumo de métricas filtrando opcionalmente por região e/ou período (AAAA-MM-DD)."""
    filtered = df
    if regiao:
        filtered = filtered[
            filtered["regiao"].astype("string").str.strip().str.lower() == regiao.strip().lower()
        ]
    if data_inicio:
        filtered = filtered[filtered["data"] >= pd.to_datetime(data_inicio, errors="coerce")]
    if data_fim:
        filtered = filtered[filtered["data"] <= pd.to_datetime(data_fim, errors="coerce")]
    if filtered.empty:
        return {"erro": "Nenhuma transação encontrada para os filtros informados."}
    return summarize(filtered)


def by_month(df):
    """Retorna o volume total e a quantidade de transações por mês."""
    return (
        df.groupby("mes")["valor"]
        .agg(["sum", "count"])
        .round(2)
        .rename(columns={"sum": "volume_brl", "count": "transacoes"})
    )


def pix_by_month(df):
    """Retorna o percentual de transações feitas via Pix em cada mês."""
    pix = df["tipo"].astype("string").str.strip().str.lower().eq("pix").fillna(False)
    return df.assign(pix=pix).groupby("mes")["pix"].mean().mul(100).round(2)


def create_charts(df):
    """Gera os gráficos de barras por categoria, linha mensal e barras por região com Plotly."""
    categories = by_category(df).reset_index()
    monthly = by_month(df).reset_index()
    regions = by_region(df).reset_index()
    return (
        px.bar(categories, x="categoria", y="valor", title="Volume por categoria (R$)"),
        px.line(monthly, x="mes", y="volume_brl", markers=True, title="Volume mensal (R$)"),
        px.bar(regions, x="regiao", y="valor", title="Volume por região (R$)"),
    )
