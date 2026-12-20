# -*- coding: utf-8 -*-
"""
KPI-Economia-BR · Camada de dados
Carregamento (com cache) e preparação dos CSVs processados pela RFB.
"""
import pandas as pd
import streamlit as st

from config import (
    ARQUIVO_BASES, ARQUIVO_FIXOS, ARQUIVO_MENSAL, ARQUIVO_RESUMO,
    CATEGORIAS,
)


@st.cache_data(show_spinner="Carregando dados da Receita Federal…")
def carregar_mensal() -> pd.DataFrame:
    """Série mensal por categoria, preços correntes (R$ milhões)."""
    df = pd.read_csv(ARQUIVO_MENSAL, encoding="utf-8-sig")
    df["data"] = pd.to_datetime(dict(year=df["ano"], month=df["mes"], day=1))
    return df.sort_values("data").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def carregar_precos_fixos() -> pd.DataFrame:
    """Série mensal a preços fixos (dez/2025, IPCA) — R$ milhões."""
    df = pd.read_csv(ARQUIVO_FIXOS, encoding="utf-8-sig")
    df["data"] = pd.to_datetime(df["mes_referencia"])
    return df.sort_values("data").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def carregar_bases() -> pd.DataFrame:
    """Arrecadação anual por base de incidência (formato longo)."""
    return pd.read_csv(ARQUIVO_BASES, encoding="utf-8-sig")


@st.cache_data(show_spinner=False)
def carregar_resumo() -> pd.DataFrame:
    """Resumo anual derivado (totais por categoria)."""
    return pd.read_csv(ARQUIVO_RESUMO, encoding="utf-8-sig")


def filtrar_anos(mensal: pd.DataFrame, anos: list[int]) -> pd.DataFrame:
    return mensal[mensal["ano"].isin(anos)].reset_index(drop=True)


def melt_categorias(mensal: pd.DataFrame) -> pd.DataFrame:
    """Converte as colunas de categoria em formato longo, com rótulos e valores
    já em R$ bilhões. Inclui 'Outros órgãos' para que a soma = total geral."""
    colunas = [c for c in CATEGORIAS if c in mensal.columns]
    long = mensal.melt(
        id_vars=["data", "ano", "mes"],
        value_vars=colunas,
        var_name="coluna",
        value_name="valor_mi",
    )
    long["categoria"] = long["coluna"].map(lambda c: CATEGORIAS[c][0])
    long["cor"] = long["coluna"].map(lambda c: CATEGORIAS[c][1])
    long["valor_bi"] = long["valor_mi"] / 1000.0
    ordem = {rot: i for i, rot in enumerate(CATEGORIAS.values())}
    long = long.sort_values(["data", "categoria"],
                            key=lambda s: s.map(ordem) if s.name == "categoria" else s)
    return long.reset_index(drop=True)


def kpis_ano(resumo: pd.DataFrame, ano: int) -> dict:
    """Indicadores do ano com variação sobre o ano anterior."""
    linha = resumo[resumo["ano"] == ano]
    if linha.empty:
        return {}
    linha = linha.iloc[0]
    anterior = resumo[resumo["ano"] == ano - 1]

    def var(col):
        if anterior.empty or pd.isna(linha[col]):
            return None
        prev = anterior.iloc[0][col]
        if pd.isna(prev) or prev == 0:
            return None
        return (linha[col] / prev - 1) * 100

    def var_soma(cols):
        atual = sum(linha[c] for c in cols)
        if anterior.empty:
            return atual, None
        prev = sum(anterior.iloc[0][c] for c in cols)
        return atual, ((atual / prev - 1) * 100 if prev else None)

    ipi_imp, ipi_imp_var = var_soma(["ipi_exceto_vinculado", "importacao_e_ipi_vinculado"])

    return {
        "total_geral": (linha["total_geral"], var("total_geral")),
        "receitas_admin_rfb": (linha["receitas_admin_rfb"], var("receitas_admin_rfb")),
        "i_renda": (linha["i_renda"], var("i_renda")),
        "contribuicoes": (linha["contribuicoes"], var("contribuicoes")),
        "receita_previdenciaria": (linha["receita_previdenciaria"],
                                   var("receita_previdenciaria")),
        "ipi_importacao": (ipi_imp, ipi_imp_var),
    }