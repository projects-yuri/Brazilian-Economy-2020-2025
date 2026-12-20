# -*- coding: utf-8 -*-
"""
KPI-Economia-BR · Configurações centrais
Cores, caminhos e rótulos compartilhados por todos os módulos.
"""
from pathlib import Path

# ---------------------------------------------------------------- cores
# Paleta principal (identidade visual do dashboard)
COR_PRIMARIA = "#83B69B"   # verde sálvia (cor principal)
COR_CLARA = "#DAF1DE"      # verde menta claro (cor secundária)
COR_ESCURA = "#2F5240"     # verde profundo (títulos/textos)
COR_MEDIA = "#5F9479"      # sálvia intermediário
COR_PALE = "#B7D8C6"       # sálvia claro
COR_FUNDO = "#F4FAF6"      # fundo suave derivado de #DAF1DE
COR_NEGATIVO = "#B4573F"   # terracota suave para variações negativas
COR_NEUTRO = "#64748B"     # cinza-azulado para apoio

# Sequência para gráficos com múltiplas séries
PALETA_GRAFICOS = [
    COR_PRIMARIA, COR_ESCURA, COR_PALE, COR_MEDIA,
    COR_CLARA, COR_NEUTRO, "#94A3B8", "#C9D8CF",
]

# ---------------------------------------------------------------- categorias
# Colunas do CSV mensal -> (rótulo de exibição, cor)
CATEGORIAS = {
    "i_renda": ("Imposto de Renda", "#83B69B"),
    "ipi_exceto_vinculado": ("IPI (exceto vinculado)", "#5F9479"),
    "importacao_e_ipi_vinculado": ("Importação e IPI-vinculado", "#B7D8C6"),
    "contribuicoes": ("Contribuições", "#2F5240"),
    "receita_previdenciaria": ("Receita previdenciária", "#DAF1DE"),
    "outros": ("Outros", "#64748B"),
    "receitas_admin_outros_orgaos": ("Outros órgãos", "#94A3B8"),
}

# Coluna exibida como subtotal/total (não entra em empilhamentos)
COLUNAS_TOTAIS = ["receitas_admin_rfb", "total_geral"]

# ---------------------------------------------------------------- bases de incidência
BASES = {
    "renda_e_propriedade": ("Renda e propriedade", "#83B69B"),
    "folha_de_salarios": ("Folha de salários", "#2F5240"),
    "bens_e_servicos": ("Bens e serviços", "#5F9479"),
    "transacoes_financeiras": ("Transações financeiras", "#B7D8C6"),
    "outros": ("Outros", "#64748B"),
}

# ---------------------------------------------------------------- caminhos
import os

DIR_STREAMLIT = Path(__file__).resolve().parent
DIR_PROJETO = DIR_STREAMLIT.parent

# Nome do CSV que marca o diretório de dados válido
_ARQUIVO_MARCO = "arrecadacao_mensal_por_categoria_2020_2025.csv"


def _resolver_diretorio_dados() -> Path:
    """Localiza os CSVs processados. Prioridade:

    1. Variável de ambiente KPI_DADOS_DIR (override manual);
    2. ../dados_processados  (canônico — atualizado por processar_dados.py);
    3. ./dados               (cópia local — permite publicar só esta pasta,
                              ex.: Streamlit Community Cloud).

    Retorna o primeiro diretório candidato que contenha o CSV-marco.
    """
    candidatos = []
    if env := os.environ.get("KPI_DADOS_DIR"):
        candidatos.append(Path(env))
    candidatos.append(DIR_PROJETO / "dados_processados")
    candidatos.append(DIR_STREAMLIT / "dados")

    for c in candidatos:
        if (c / _ARQUIVO_MARCO).exists():
            return c

    raise FileNotFoundError(
        "Diretório de dados não encontrado. Procurei em:\n"
        + "\n".join(f"  - {c}" for c in candidatos)
        + "\n\nGere os CSVs com `python processar_dados.py` na raiz do projeto "
        "ou copie-os para ./dados nesta pasta."
    )


CAMINHO_DADOS = _resolver_diretorio_dados()

ARQUIVO_MENSAL = CAMINHO_DADOS / _ARQUIVO_MARCO
ARQUIVO_FIXOS = CAMINHO_DADOS / "arrecadacao_mensal_precos_fixos_2020_2025.csv"
ARQUIVO_BASES = CAMINHO_DADOS / "arrecadacao_anual_por_base_incidencia_2020_2025.csv"
ARQUIVO_RESUMO = CAMINHO_DADOS / "arrecadacao_anual_resumo_2020_2025.csv"

# ---------------------------------------------------------------- textos
FONTE = (
    "Fonte: Relatórios Mensais de Arrecadação Federal — "
    "Receita Federal do Brasil / Ministério da Fazenda (gov.br)"
)
UNIDADE = "Valores em R$ bilhões"