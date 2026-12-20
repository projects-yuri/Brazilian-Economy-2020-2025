# -*- coding: utf-8 -*-
"""
KPI-Economia-BR · Componentes de interface
CSS do tema, cards de KPI, formatação numérica e sidebar de filtros.
"""
import streamlit as st

from config import (
    COR_CLARA, COR_ESCURA, COR_FUNDO, COR_MEDIA, COR_NEGATIVO, COR_PRIMARIA,
    FONTE,
)

# ---------------------------------------------------------------- formatação

def formatar_brl(milhoes: float) -> str:
    """Formata valor em R$ milhões para exibição brasileira (mi/bi/tri)."""
    v = abs(milhoes)
    sinal = "-" if milhoes < 0 else ""
    if v >= 1_000_000:      # >= R$ 1 trilhão (em milhões)
        return f"{sinal}R$ {v / 1_000_000:,.2f} tri".replace(",", "X").replace(".", ",").replace("X", ".")
    if v >= 1_000:          # >= R$ 1 bilhão (em milhões)
        return f"{sinal}R$ {v / 1_000:,.1f} bi".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sinal}R$ {v:,.1f} mi".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_pct(valor) -> str:
    if valor is None:
        return "—"
    return f"{valor:+.1f}%".replace(".", ",")


# ---------------------------------------------------------------- CSS

CSS = f"""
<style>
    /* Fundo geral */
    [data-testid="stAppViewContainer"] {{
        background: linear-gradient(180deg, {COR_FUNDO} 0%, #FFFFFF 340px);
    }}
    [data-testid="stHeader"] {{
        background: transparent;
    }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {COR_CLARA} 0%, {COR_FUNDO} 100%);
        border-right: 1px solid rgba(131, 182, 155, .35);
    }}
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {{
        color: {COR_ESCURA};
    }}

    /* Títulos */
    h1, h2, h3 {{
        color: {COR_ESCURA} !important;
        font-weight: 700;
    }}
    .titulo-app {{
        font-size: 2rem;
        font-weight: 800;
        color: {COR_ESCURA};
        letter-spacing: -.5px;
        margin-bottom: 0;
    }}
    .subtitulo-app {{
        color: {COR_MEDIA};
        font-size: .95rem;
        margin-top: 2px;
    }}
    .linha-destaque {{
        height: 4px;
        width: 72px;
        background: linear-gradient(90deg, {COR_PRIMARIA}, {COR_CLARA});
        border-radius: 4px;
        margin: 10px 0 18px 0;
    }}

    /* Cards de KPI */
    .kpi-card {{
        background: linear-gradient(145deg, {COR_CLARA} 0%, #FFFFFF 85%);
        border: 1px solid rgba(131, 182, 155, .40);
        border-radius: 14px;
        padding: 16px 18px 14px 18px;
        box-shadow: 0 2px 10px rgba(47, 82, 64, .07);
        height: 100%;
        transition: transform .15s ease, box-shadow .15s ease;
    }}
    .kpi-card:hover {{
        transform: translateY(-3px);
        box-shadow: 0 6px 18px rgba(47, 82, 64, .13);
    }}
    .kpi-label {{
        font-size: .72rem;
        font-weight: 700;
        color: {COR_MEDIA};
        text-transform: uppercase;
        letter-spacing: .6px;
        margin-bottom: 6px;
        min-height: 2.1em;
    }}
    .kpi-value {{
        font-size: 1.55rem;
        font-weight: 800;
        color: {COR_ESCURA};
        line-height: 1.15;
        letter-spacing: -.5px;
    }}
    .kpi-delta {{
        display: inline-block;
        margin-top: 8px;
        padding: 2px 10px;
        border-radius: 999px;
        font-size: .74rem;
        font-weight: 700;
    }}
    .delta-pos {{
        color: {COR_ESCURA};
        background: rgba(131, 182, 155, .28);
    }}
    .delta-neg {{
        color: {COR_NEGATIVO};
        background: rgba(180, 87, 63, .14);
    }}
    .delta-neutro {{
        color: #64748B;
        background: rgba(100, 116, 139, .12);
    }}
    .kpi-anno {{
        font-size: .72rem;
        color: #8AA093;
        margin-top: 6px;
    }}

    /* Abas */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
        background: transparent;
    }}
    .stTabs [data-baseweb="tab"] {{
        background: {COR_CLARA};
        border-radius: 10px 10px 0 0;
        color: {COR_ESCURA};
        font-weight: 600;
        padding: 8px 18px;
        border: 1px solid rgba(131, 182, 155, .35);
        border-bottom: none;
    }}
    .stTabs [aria-selected="true"] {{
        background: {COR_PRIMARIA} !important;
        color: #FFFFFF !important;
    }}

    /* Rodapé */
    .rodape {{
        margin-top: 34px;
        padding-top: 14px;
        border-top: 1px solid rgba(131, 182, 155, .35);
        font-size: .78rem;
        color: #8AA093;
        line-height: 1.6;
    }}

    /* Tabela */
    [data-testid="stDataFrame"] {{
        border-radius: 10px;
    }}
</style>
"""


def aplicar_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------- cards

def card_kpi(col, rotulo: str, valor_mi: float, delta_pct=None, anno: str = "") -> None:
    """Renderiza um card de KPI dentro de uma coluna Streamlit."""
    if delta_pct is None:
        classe, texto = "delta-neutro", "sem base de comparação"
    elif delta_pct >= 0:
        classe, texto = "delta-pos", f"▲ {formatar_pct(delta_pct)}"
    else:
        classe, texto = "delta-neg", f"▼ {formatar_pct(delta_pct)}"
    anno_html = f'<div class="kpi-anno">{anno}</div>' if anno else ""
    col.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{rotulo}</div>
            <div class="kpi-value">{formatar_brl(valor_mi)}</div>
            <span class="kpi-delta {classe}">{texto}</span>
            {anno_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def linha_kpis(resumo_kpis: dict, anno: int) -> None:
    """Linha com 6 cards de KPI."""
    cols = st.columns(6)
    itens = [
        ("Receita federal total", "total_geral"),
        ("Adm. pela RFB", "receitas_admin_rfb"),
        ("Imposto de Renda", "i_renda"),
        ("Contribuições", "contribuicoes"),
        ("Previdenciária", "receita_previdenciaria"),
        ("IPI + Importação", "ipi_importacao"),
    ]
    for col, (rotulo, chave) in zip(cols, itens):
        valor, delta = resumo_kpis.get(chave, (0, None))
        card_kpi(col, rotulo, valor, delta, anno=f"ano {anno} vs {anno - 1}" if delta is not None else "")


# ---------------------------------------------------------------- sidebar

def barra_lateral(anos: list[int]) -> dict:
    """Filtros da sidebar. Retorna dict com as escolhas."""
    with st.sidebar:
        st.markdown(
            f"""
            <div class="titulo-app" style="font-size:1.3rem">🇧🇷 KPI Economia BR</div>
            <div class="subtitulo-app">Arrecadação federal · 2020–2025</div>
            <div class="linha-destaque"></div>
            """,
            unsafe_allow_html=True,
        )

        anos_sel = st.multiselect(
            "Anos no período",
            options=anos,
            default=anos,
            help="Filtra os gráficos mensais e a comparação anual.",
        )

        st.divider()
        ano_foco = st.selectbox(
            "Ano em foco (bases e KPIs)",
            options=anos,
            index=len(anos) - 1,
        )

        st.divider()
        st.caption(
            "📊 Dados: Relatórios Mensais de Arrecadação Federal (RFB).\n\n"
            "💰 Valores nominais em R$ bilhões, salvo indicação de "
            "**preços fixos** (dez/2025, IPCA)."
        )

    return {"anos": anos_sel if anos_sel else anos, "ano_foco": ano_foco}


def rodape() -> None:
    st.markdown(
        f"""
        <div class="rodape">
            {FONTE}<br>
            Dados processados de jan/2020 a dez/2025 · Série anual por base de
            incidência de 2025 parcial (jan–nov) · Dashboard gerado em
            dezembro/2026.
        </div>
        """,
        unsafe_allow_html=True,
    )