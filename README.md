# KPI-Economia-BR · Dashboard Streamlit

Dashboard interativo da **arrecadação federal brasileira (2020–2025)**, com dados da
Receita Federal / Ministério da Fazenda. Identidade visual em **#DAF1DE** (verde menta)
e **#83B69B** (verde sálvia).

## Como executar

```bash
pip install -r requirements.txt
streamlit run app.py
```

Não é preciso mais nada: **os 4 CSVs já estão incluídos em `dados/`** (32 KB).

### De onde os dados são carregados (prioridade)

1. Variável de ambiente `KPI_DADOS_DIR` (override manual);
2. `../dados_processados/` — diretório canônico do projeto, atualizado por
   `processar_dados.py`;
3. `./dados/` — cópia incluída nesta pasta, que torna o dashboard **autossuficiente**
   (útil para publicar só esta pasta, ex.: Streamlit Community Cloud).

### Atualizar a cópia local após reprocessar os dados

Na raiz do projeto:

```bash
python processar_dados.py
cp dados_processados/*.csv "Streamlit Code/dados/"
```

## Estrutura modular

| Arquivo | Papel |
|---|---|
| `app.py` | **Ponto de entrada** — conecta todos os módulos, define página, sidebar e abas |
| `config.py` | Cores, caminhos dos dados (com fallback), rótulos e dicionário de categorias/bases |
| `dados.py` | Carregamento com cache (`st.cache_data`) e preparação (melt, KPIs, filtros) |
| `componentes_ui.py` | CSS do tema, cards de KPI, sidebar de filtros, formatação R$ (mi/bi/tri) |
| `graficos.py` | Figuras Plotly Express com tema consistente |
| `dados/` | Cópia dos 4 CSVs processados (deploy autossuficiente) |
| `.streamlit/config.toml` | Tema nativo do Streamlit (widgets, sidebar, texto) |
| `requirements.txt` | Dependências: streamlit, pandas, plotly |

## Abas do dashboard

1. **📊 Tendências** — total geral mensal (área) e série nominal vs. preços fixos (IPCA)
2. **🧩 Composição** — barras anuais empilhadas por categoria e detalhamento mensal
3. **🎯 Base de incidência** — rosca do ano em foco + evolução anual + tabela
4. **📈 Análise anual** — variação % total a/a, variação por categoria e resumo anual

## Filtros (sidebar)

- **Anos no período** (multiselect) — filtra gráficos mensais e anuais
- **Ano em foco** (selectbox) — define KPIs, rosca e tabela de bases

## Dados

Séries mensais e anuais em `../dados_processados/` (ver `../README.md` para o
dicionário completo). Valores em R$ milhões nos CSVs; o dashboard converte para
R$ bilhões na exibição. Base de incidência de 2025 é parcial (jan–nov), conforme
o último relatório disponível.

**Fonte:** Relatórios Mensais de Arrecadação Federal — Receita Federal do Brasil.