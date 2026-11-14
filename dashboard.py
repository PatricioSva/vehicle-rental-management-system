
"""
PROJETO INTEGRADOR — LOCADORA DE VEÍCULOS

Módulo: Dashboard Gerencial
Desenvolvedor: Alysson Henrique Patrício da Silva

Responsabilidade:
Apresentar indicadores, gráficos e análises das locações.

Tecnologias:
- Python
- Pandas
- Streamlit
"""

from pathlib import Path
from decimal import Decimal

import pandas as pd
import streamlit as st

from analise_dados import carregar_dados
from funcoes import formatar_moeda


# ==================================================
# 1. CONFIGURAÇÃO
# ==================================================

PASTA_PROJETO = Path(__file__).resolve().parent
PASTA_RELATORIOS = PASTA_PROJETO / "relatorios"
ARQUIVO_CSV = PASTA_RELATORIOS / "locacoes.csv"

st.set_page_config(
    page_title="Locadora | Dashboard",
    page_icon="🚗",
    layout="wide"
)


def moeda(valor):
    return formatar_moeda(Decimal(str(valor)))


# ==================================================
# 2. CABEÇALHO
# ==================================================

st.title("🚗 Locadora de Veículos")
st.subheader("Painel Gerencial")

st.caption(
    "Projeto Integrador — Ciência da Computação | UNIESP"
)

st.divider()


# ==================================================
# 3. CARREGAMENTO DOS DADOS
# ==================================================

if not ARQUIVO_CSV.exists():

    st.warning(
        "Nenhum relatório de locações foi encontrado."
    )

    st.info(
        "Execute o sistema principal e utilize a opção "
        "12 ou 13 para gerar os arquivos CSV."
    )

    st.stop()


try:
    dados = carregar_dados(ARQUIVO_CSV)

except (ValueError, OSError, pd.errors.ParserError) as erro:

    st.error(f"Não foi possível carregar os dados: {erro}")
    st.stop()


if dados.empty:

    st.info(
        "O arquivo existe, mas ainda não há locações "
        "registradas para analisar."
    )

    st.stop()


# ==================================================
# 4. FILTROS INTERATIVOS
# ==================================================

st.sidebar.header("Filtros")

marcas = sorted(dados["marca"].dropna().unique().tolist())

marca_selecionada = st.sidebar.selectbox(
    "Marca",
    ["Todas"] + marcas
)

dados_filtrados = dados.copy()

if marca_selecionada != "Todas":
    dados_filtrados = dados_filtrados[
        dados_filtrados["marca"] == marca_selecionada
    ]

modelos = sorted(
    dados_filtrados["modelo"].dropna().unique().tolist()
)

modelo_selecionado = st.sidebar.selectbox(
    "Modelo",
    ["Todos"] + modelos
)

if modelo_selecionado != "Todos":
    dados_filtrados = dados_filtrados[
        dados_filtrados["modelo"] == modelo_selecionado
    ]

situacao_selecionada = st.sidebar.selectbox(
    "Situação",
    ["Todas", "ativa", "devolvida"]
)

if situacao_selecionada != "Todas":
    dados_filtrados = dados_filtrados[
        dados_filtrados["situacao"] == situacao_selecionada
    ]


# ==================================================
# 5. INDICADORES GERAIS
# ==================================================

st.header("Indicadores Gerais")

total_locacoes = len(dados_filtrados)

valor_contratado = dados_filtrados["total_final"].sum()

total_seguros = dados_filtrados["seguro"].sum()

total_descontos = dados_filtrados["desconto_valor"].sum()

media_dias = (
    dados_filtrados["dias"].mean()
    if total_locacoes > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Locações",
    total_locacoes
)

col2.metric(
    "Valor contratado",
    moeda(valor_contratado)
)

col3.metric(
    "Total de seguros",
    moeda(total_seguros)
)

col4.metric(
    "Total de descontos",
    moeda(total_descontos)
)

st.metric(
    "Duração média das locações",
    f"{media_dias:.1f} dias"
)

st.caption(
    "Valores contratados não representam "
    "necessariamente pagamentos recebidos."
)

st.divider()


# ==================================================
# 6. RANKING DOS VEÍCULOS
# ==================================================

st.header("Ranking dos Modelos")

if not dados_filtrados.empty:

    ranking = dados_filtrados.groupby(
        ["marca", "modelo"],
        as_index=False
    ).agg(
        locacoes=("codigo", "count"),
        valor_contratado=("total_final", "sum")
    )

    ranking = ranking.sort_values(
        "locacoes",
        ascending=False
    )

    ranking["veiculo"] = (
        ranking["marca"] + " " + ranking["modelo"]
    )

    st.bar_chart(
        ranking.set_index("veiculo")["locacoes"]
    )

    st.dataframe(
        ranking[
            ["marca", "modelo", "locacoes", "valor_contratado"]
        ],
        hide_index=True,
        use_container_width=True
    )

else:
    ranking = pd.DataFrame()

    st.info(
        "Nenhuma locação corresponde aos filtros selecionados."
    )

st.divider()


# ==================================================
# 7. EVOLUÇÃO MENSAL
# ==================================================

st.header("Evolução Mensal")

dados_mensais = dados_filtrados.dropna(
    subset=["data_locacao"]
).copy()

if not dados_mensais.empty:

    dados_mensais["mes"] = (
        dados_mensais["data_locacao"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    resumo_mensal = dados_mensais.groupby(
        "mes",
        as_index=False
    ).agg(
        locacoes=("codigo", "count"),
        valor_contratado=("total_final", "sum")
    )

    esquerda, direita = st.columns(2)

    with esquerda:

        st.subheader("Quantidade de locações")

        st.line_chart(
            resumo_mensal.set_index("mes")["locacoes"]
        )

    with direita:

        st.subheader("Valor contratado por mês")

        st.line_chart(
            resumo_mensal.set_index("mes")["valor_contratado"]
        )

    st.caption(
        "Os gráficos apresentam meses com registros. "
        "Meses ausentes não são automaticamente considerados zero."
    )

else:

    st.info(
        "Não existem datas válidas para análise mensal."
    )

st.divider()


# ==================================================
# 8. SITUAÇÃO DAS LOCAÇÕES
# ==================================================

st.header("Situação dos Contratos")

situacoes = (
    dados_filtrados["situacao"]
    .value_counts()
)

if not situacoes.empty:

    st.bar_chart(situacoes)

else:

    st.info("Nenhum contrato para apresentar.")


# ==================================================
# 9. RESULTADOS DO MACHINE LEARNING
# ==================================================

st.divider()
st.header("Experimento de Machine Learning")

arquivos_ml = sorted(
    PASTA_RELATORIOS.glob("experimento_ml_*.csv")
)

if arquivos_ml:

    arquivo_escolhido = st.selectbox(
        "Selecione um experimento",
        arquivos_ml,
        format_func=lambda caminho: caminho.stem
    )

    try:
        previsoes = pd.read_csv(
            arquivo_escolhido,
            sep=";",
            encoding="utf-8-sig"
        )

        colunas_ml = [
            "mes",
            "observado",
            "previsao_ml",
            "previsao_referencia"
        ]

        if not set(colunas_ml).issubset(previsoes.columns):
            st.warning(
                "O arquivo não possui as colunas esperadas."
            )

        else:
            for coluna in colunas_ml[1:]:
                previsoes[coluna] = pd.to_numeric(
                    previsoes[coluna],
                    errors="coerce"
                )

            previsoes = (
                previsoes.dropna(subset=colunas_ml)
                .sort_values("mes")
            )

            if not previsoes.empty:

                st.line_chart(
                    previsoes.set_index("mes")[
                        [
                            "observado",
                            "previsao_ml",
                            "previsao_referencia"
                        ]
                    ]
                )

                st.dataframe(
                    previsoes,
                    hide_index=True,
                    use_container_width=True
                )

            else:
                st.warning(
                    "Não existem previsões válidas nesse arquivo."
                )

    except (ValueError, OSError, pd.errors.ParserError) as erro:
        st.error(f"Erro ao carregar experimento: {erro}")

else:

    st.info(
        "Nenhum experimento encontrado. "
        "Execute a opção 14 no sistema principal."
    )

st.caption(
    "Os experimentos de ML são demonstrativos e "
    "não constituem previsões comerciais validadas."
)


# ==================================================
# 10. EXPORTAÇÃO DOS INDICADORES
# ==================================================

st.divider()
st.header("Exportar Indicadores")

if not ranking.empty:

    arquivo_exportacao = ranking.to_csv(
        sep=";",
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Baixar ranking dos modelos (CSV)",
        data=arquivo_exportacao,
        file_name="ranking_modelos.csv",
        mime="text/csv"
    )

st.caption(
    "Este painel apresenta dados agregados e não exibe "
    "nomes de clientes ou placas dos veículos."
)

st.success("Painel carregado!")
