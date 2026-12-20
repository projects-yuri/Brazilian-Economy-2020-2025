# -*- coding: utf-8 -*-
"""
KPI-Economia-BR · Dashboard de Arrecadação Federal
===================================================
Ponto de entrada do Streamlit — conecta os módulos:

    config.py          cores, caminhos e rótulos
    dados.py           carregamento e preparação dos CSVs (cache)
    componentes_ui.py  CSS, cards de KPI, sidebar e formatação
    graficos.py        figuras Plotly

Executar (a partir desta pasta):
    streamlit run app.py
"""
import streamlit as st

import componentes_ui as ui
import dados
from config import BASES
import graficos as gr

# ---------------------------------------------------------------- página
st.set_page_config(
    page_title="KPI Economia BR · Arrecadação Federal",
    page_icon="🇧🇷",
    layout="wide",
    initial_sidebar_state="expanded",
)

ui.aplicar_css()

# ---------------------------------------------------------------- dados
try:
    mensal = dados.carregar_mensal()
    fixos = dados.carregar_precos_fixos()
    bases = dados.carregar_bases()
    resumo = dados.carregar_resumo()
except FileNotFoundError as e:
    st.error(
        "Arquivos de dados não encontrados. Execute antes `processar_dados.py` "
        "na pasta raiz do projeto para gerar `dados_processados/`.\n\n"
        f"Detalhe: {e}"
    )
    st.stop()

anos = sorted(mensal["ano"].unique().tolist())

# ---------------------------------------------------------------- sidebar
filtros = ui.barra_lateral(anos)
anos_sel, ano_foco = filtros["anos"], filtros["ano_foco"]

# ---------------------------------------------------------------- cabeçalho
st.markdown(
    f"""
    <div class="titulo-app">Arrecadação Federal do Brasil</div>
    <div class="subtitulo-app">
        Receita Federal / Ministério da Fazenda · jan/2020 – dez/2025 ·
        valores nominais em R$ bilhões
    </div>
    <div class="linha-destaque"></div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- KPIs
kpis = dados.kpis_ano(resumo, ano_foco)
if kpis:
    ui.linha_kpis(kpis, ano_foco)
    st.write("")

# ---------------------------------------------------------------- abas
aba_tend, aba_comp, aba_bases, aba_anual = st.tabs(
    ["📊 Tendências", "🧩 Composição", "🎯 Base de incidência", "📈 Análise anual"]
)

# == Aba 1 · Tendências =====================================================
with aba_tend:
    mensal_f = dados.filtrar_anos(mensal, anos_sel)

    st.markdown("#### Total geral da receita federal · mês a mês")
    st.plotly_chart(gr.tendencia_mensal(mensal_f), width="stretch")

    st.markdown("#### Receitas administradas pela RFB · preços correntes vs. reais")
    st.caption(
        "A série deflacionada (IPCA, base dezembro/2025) mostra o crescimento "
        "real do tributo, sem efeito da inflação do período."
    )
    fixos_f = fixos[fixos["data"].dt.year.isin(anos_sel)]
    st.plotly_chart(gr.nominal_vs_real(mensal_f, fixos_f), width="stretch")

# == Aba 2 · Composição =====================================================
with aba_comp:
    st.markdown("#### Composição anual por categoria")
    resumo_f = resumo[resumo["ano"].isin(anos_sel)]
    st.plotly_chart(gr.barras_anuais_empilhadas(resumo_f), width="stretch")

    st.markdown("#### Detalhamento mensal por categoria")
    long = dados.melt_categorias(mensal_f)
    st.plotly_chart(gr.area_mensal_empilhada(long), width="stretch")

# == Aba 3 · Base de incidência =============================================
with aba_bases:
    st.markdown(f"#### Arrecadação da RFB por base de incidência · {ano_foco}")
    col_donut, col_info = st.columns([3, 2])

    with col_donut:
        st.plotly_chart(gr.donut_base(bases, ano_foco), width="stretch")

    with col_info:
        tabela = bases[
            (bases["ano"] == ano_foco) & (bases["base_incidencia"] != "total")
        ][["base_incidencia", "valor_rs_milhoes", "participacao_pct",
           "variacao_pct_ano_anterior"]].copy()
        tabela["base_incidencia"] = tabela["base_incidencia"].map(
            lambda b: BASES.get(b, (b,))[0]
        )
        tabela.columns = ["Base", "Valor (R$ mi)", "Participação (%)", "Var. a/a (%)"]
        st.dataframe(tabela, hide_index=True, width="stretch")
        st.caption(
            f"2025 parcial (jan–nov) no ano de foco, conforme o relatório "
            f"mais recente disponível." if ano_foco == 2025 else ""
        )

    st.markdown("#### Evolução anual por base")
    st.plotly_chart(gr.barras_base_anual(bases[bases["ano"].isin(anos_sel)]),
                    width="stretch")

# == Aba 4 · Análise anual ==================================================
with aba_anual:
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### Variação do total geral · % a/a")
        st.plotly_chart(gr.variacao_total_anual(resumo), width="stretch")

    with col_b:
        st.markdown(f"#### Variação por categoria · {ano_foco} vs {ano_foco - 1}")
        fig_var = gr.variacao_categorias(resumo, ano_foco)
        if fig_var is not None:
            st.plotly_chart(fig_var, width="stretch")
        else:
            st.info("Sem ano anterior disponível para comparação.")

    st.markdown("#### Resumo anual (R$ milhões)")
    exibicao = resumo.copy()
    for col in exibicao.columns:
        if exibicao[col].dtype == "float64":
            exibicao[col] = exibicao[col].round(1)
    st.dataframe(exibicao, hide_index=True, width="stretch")

# ---------------------------------------------------------------- rodapé
ui.rodape()