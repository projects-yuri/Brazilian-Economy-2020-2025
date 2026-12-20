# -*- coding: utf-8 -*-
"""
KPI-Economia-BR · Gráficos (Plotly Express)
Todas as figuras do dashboard, com tema consistente nas cores #DAF1DE / #83B69B.
"""
import pandas as pd
import plotly.express as px

from config import (
    BASES, CATEGORIAS, COR_CLARA, COR_ESCURA, COR_MEDIA, COR_NEGATIVO,
    COR_PRIMARIA,
)

ALTURA_PADRAO = 420


def _estilo(fig, altura=ALTURA_PADRAO, legenda=True):
    """Aplica o tema visual padrão a uma figura Plotly."""
    fig.update_layout(
        template="plotly_white",
        height=altura,
        margin=dict(l=10, r=10, t=30 if legenda else 10, b=10),
        font=dict(color=COR_ESCURA, size=13),
        title=None,
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="left", x=0,
            bgcolor="rgba(0,0,0,0)",
        ) if legenda else dict(visible=False),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_yaxes(
        title_text="R$ bilhões",
        gridcolor="rgba(131,182,155,.22)",
        zerolinecolor="rgba(131,182,155,.4)",
    )
    fig.update_xaxes(
        showgrid=False,
        zerolinecolor="rgba(131,182,155,.4)",
    )
    return fig


# ---------------------------------------------------------------- visão geral

def tendencia_mensal(mensal: pd.DataFrame):
    """Área: total geral da receita federal, mês a mês (R$ bi)."""
    df = mensal[["data", "total_geral"]].copy()
    df["total_geral"] = df["total_geral"] / 1000.0
    fig = px.area(
        df, x="data", y="total_geral",
        labels={"data": "", "total_geral": "Total geral"},
    )
    fig.update_traces(
        line=dict(color=COR_PRIMARIA, width=2.5),
        fillcolor="rgba(131,182,155,.35)",
        hovertemplate="R$ %{y:,.0f} bi<extra></extra>",
    )
    return _estilo(fig)


def nominal_vs_real(mensal: pd.DataFrame, fixos: pd.DataFrame):
    """Linhas: receitas administradas pela RFB — preços correntes vs fixos."""
    a = mensal[["data", "receitas_admin_rfb"]].copy()
    a["receitas_admin_rfb"] = a["receitas_admin_rfb"] / 1000.0
    b = fixos[["data", "impostos_e_contribuicoes_rfb"]].copy()
    b["impostos_e_contribuicoes_rfb"] = b["impostos_e_contribuicoes_rfb"] / 1000.0
    m = a.merge(b, on="data", how="inner")

    fig = px.line(m, x="data", y=["receitas_admin_rfb", "impostos_e_contribuicoes_rfb"])
    fig.data[0].update(
        name="Preços correntes",
        line=dict(color=COR_PRIMARIA, width=2.5),
        hovertemplate="R$ %{y:,.0f} bi<extra>Corrente</extra>",
    )
    fig.data[1].update(
        name="Preços fixos (dez/2025)",
        line=dict(color=COR_ESCURA, width=2.5, dash="dash"),
        hovertemplate="R$ %{y:,.0f} bi<extra>Fixos</extra>",
    )
    return _estilo(fig)


# ---------------------------------------------------------------- composição

CORES_EMPILHAMENTO = {rot: cor for rot, cor in CATEGORIAS.values()}


def barras_anuais_empilhadas(resumo: pd.DataFrame):
    """Barras empilhadas: composição anual da receita federal (R$ bi)."""
    colunas = [c for c in CATEGORIAS if c in resumo.columns]
    df = resumo[["ano"] + colunas].copy()
    df = df.melt(id_vars="ano", var_name="categoria", value_name="valor_mi")
    df["categoria"] = df["categoria"].map(lambda c: CATEGORIAS[c][0])
    df["valor_bi"] = df["valor_mi"] / 1000.0

    fig = px.bar(
        df, x="ano", y="valor_bi", color="categoria",
        color_discrete_map=CORES_EMPILHAMENTO,
        labels={"ano": "", "valor_bi": "R$ bilhões", "categoria": ""},
        text_auto=".0f",
    )
    fig.update_traces(
        hovertemplate="%{fullData.name}: R$ %{y:,.0f} bi<extra></extra>",
        marker_line_width=0,
    )
    fig.update_layout(barmode="stack", xaxis_tickangle=0)
    return _estilo(fig, altura=460)


def area_mensal_empilhada(long: pd.DataFrame):
    """Área empilhada mensal por categoria (valores já em R$ bi)."""
    fig = px.area(
        long, x="data", y="valor_bi", color="categoria",
        color_discrete_map=CORES_EMPILHAMENTO,
        labels={"data": "", "valor_bi": "R$ bilhões", "categoria": ""},
    )
    fig.update_traces(hovertemplate="%{fullData.name}: R$ %{y:,.0f} bi<extra></extra>")
    return _estilo(fig, altura=460)


# ---------------------------------------------------------------- bases de incidência

def donut_base(bases: pd.DataFrame, ano: int):
    """Rosca: arrecadação RFB por base de incidência no ano."""
    df = bases[(bases["ano"] == ano) & (bases["base_incidencia"] != "total")].copy()
    df["base"] = df["base_incidencia"].map(lambda b: BASES[b][0])
    df["cor"] = df["base_incidencia"].map(lambda b: BASES[b][1])
    df["valor_bi"] = df["valor_rs_milhoes"] / 1000.0

    fig = px.pie(
        df, names="base", values="valor_bi", color="base",
        color_discrete_map={BASES[b][0]: BASES[b][1] for b in BASES},
        hole=0.58,
    )
    fig.update_traces(
        textposition="inside",
        texttemplate="<b>%{percent}</b>",
        hovertemplate="%{label}<br>R$ %{value:,.0f} bi (%{percent})<extra></extra>",
        marker=dict(line=dict(color="#FFFFFF", width=2)),
        sort=False,
    )
    fig.update_layout(showlegend=True, legend=dict(orientation="v", x=1.0, y=0.5))
    return _estilo(fig, altura=400, legenda=False)


def barras_base_anual(bases: pd.DataFrame):
    """Barras empilhadas anuais por base de incidência (R$ bi)."""
    df = bases[bases["base_incidencia"] != "total"].copy()
    df["base"] = df["base_incidencia"].map(lambda b: BASES[b][0])
    df["valor_bi"] = df["valor_rs_milhoes"] / 1000.0

    fig = px.bar(
        df, x="ano", y="valor_bi", color="base",
        color_discrete_map={BASES[b][0]: BASES[b][1] for b in BASES},
        labels={"ano": "", "valor_bi": "R$ bilhões", "base": ""},
    )
    fig.update_traces(
        hovertemplate="%{fullData.name}: R$ %{y:,.0f} bi<extra></extra>",
        marker_line_width=0,
    )
    fig.update_layout(barmode="stack")
    return _estilo(fig, altura=460)


# ---------------------------------------------------------------- variações

def variacao_total_anual(resumo: pd.DataFrame):
    """Barras: variação % do total geral sobre o ano anterior."""
    df = resumo.dropna(subset=["total_geral_var_pct"]).copy()
    cores = [COR_PRIMARIA if v >= 0 else COR_NEGATIVO for v in df["total_geral_var_pct"]]

    fig = px.bar(
        df, x="ano", y="total_geral_var_pct",
        labels={"ano": "", "total_geral_var_pct": "Variação %"},
        text_auto=".1f",
    )
    fig.update_traces(
        marker_color=cores,
        hovertemplate="%{x}: %{y:+.1f}%<extra></extra>",
        texttemplate="%{y:+.1f}%",
    )
    fig.add_hline(y=0, line_color=COR_MEDIA, line_width=1)
    return _estilo(fig, altura=380, legenda=False)


def variacao_categorias(resumo: pd.DataFrame, ano: int):
    """Barras horizontais: variação % de cada categoria no ano vs anterior."""
    if ano - 1 not in set(resumo["ano"]) or ano not in set(resumo["ano"]):
        return None
    atual = resumo[resumo["ano"] == ano].iloc[0]
    anterior = resumo[resumo["ano"] == ano - 1].iloc[0]

    linhas = []
    for col, (rotulo, _) in CATEGORIAS.items():
        if col in resumo.columns and pd.notna(atual[col]) and anterior[col]:
            linhas.append([rotulo, (atual[col] / anterior[col] - 1) * 100])
    df = pd.DataFrame(linhas, columns=["categoria", "variacao"]).sort_values("variacao")

    fig = px.bar(
        df, y="categoria", x="variacao", orientation="h",
        color="variacao",
        color_continuous_scale=[COR_NEGATIVO, COR_CLARA, COR_PRIMARIA],
        labels={"categoria": "", "variacao": "Variação %"},
        text_auto=".1f",
    )
    fig.update_traces(hovertemplate="%{y}: %{x:+.1f}%<extra></extra>")
    fig.update_coloraxes(showscale=False)
    return _estilo(fig, altura=420, legenda=False)