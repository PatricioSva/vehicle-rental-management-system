
"""
PROJETO INTEGRADOR — LOCADORA DE VEÍCULOS

Módulo: Análise de Dados
Responsabilidade: leitura, tratamento e análise das locações.

Biblioteca principal: Pandas
"""

from pathlib import Path
from decimal import Decimal

import pandas as pd

from funcoes import formatar_moeda


# ==================================================
# 1. LEITURA E VALIDAÇÃO DOS DADOS
# ==================================================

def carregar_dados(caminho_csv):

    caminho_csv = Path(caminho_csv)

    if not caminho_csv.exists():
        raise ValueError("Arquivo CSV não encontrado.")

    dados = pd.read_csv(
        caminho_csv,
        sep=";",
        encoding="utf-8-sig"
    )

    colunas_obrigatorias = [
        "codigo",
        "data_locacao",
        "marca",
        "modelo",
        "dias",
        "aluguel",
        "seguro",
        "desconto_valor",
        "total_final",
        "situacao"
    ]

    for coluna in colunas_obrigatorias:
        if coluna not in dados.columns:
            raise ValueError(
                f"Coluna obrigatória ausente: {coluna}"
            )

    colunas_numericas = [
        "dias",
        "aluguel",
        "seguro",
        "desconto_valor",
        "total_final"
    ]

    for coluna in colunas_numericas:
        dados[coluna] = pd.to_numeric(
            dados[coluna],
            errors="raise"
        )

    dados["data_locacao"] = pd.to_datetime(
        dados["data_locacao"],
        errors="coerce"
    )

    return dados


# ==================================================
# 2. FORMATAÇÃO DOS INDICADORES
# ==================================================

def moeda(valor):
    return formatar_moeda(Decimal(str(valor)))


# ==================================================
# 3. ANÁLISE E GERAÇÃO DOS RELATÓRIOS
# ==================================================

def analisar_csv(caminho_csv, pasta_saida):

    print("\n========== ANÁLISE DE DADOS ==========")

    pasta_saida = Path(pasta_saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)

    dados = carregar_dados(caminho_csv)

    # Indicadores gerais

    quantidade_locacoes = len(dados)

    total_contratado = dados["total_final"].sum()
    total_alugueis = dados["aluguel"].sum()
    total_seguros = dados["seguro"].sum()
    total_descontos = dados["desconto_valor"].sum()

    media_dias = (
        dados["dias"].mean()
        if quantidade_locacoes > 0
        else 0
    )

    locacoes_ativas = (
        dados["situacao"].eq("ativa").sum()
    )

    locacoes_devolvidas = (
        dados["situacao"].eq("devolvida").sum()
    )

    print("\n--- INDICADORES GERAIS ---")

    print(f"Quantidade de locações: {quantidade_locacoes}")

    print(f"Locações ativas: {locacoes_ativas}")
    print(f"Locações devolvidas: {locacoes_devolvidas}")

    print(f"Total dos aluguéis: {moeda(total_alugueis)}")
    print(f"Total dos seguros: {moeda(total_seguros)}")

    print(f"Total de descontos: {moeda(total_descontos)}")
    print(f"Total contratado: {moeda(total_contratado)}")

    print(f"Duração média: {media_dias:.2f} dias")

    # ==================================================
    # 4. ANÁLISE POR MODELO
    # ==================================================

    if not dados.empty:

        resumo_modelos = dados.groupby(
            ["marca", "modelo"],
            as_index=False
        ).agg(
            locacoes=("codigo", "count"),
            valor_contratado=("total_final", "sum"),
            valor_seguros=("seguro", "sum")
        )

        resumo_modelos = resumo_modelos.sort_values(
            "locacoes",
            ascending=False
        )

    else:
        resumo_modelos = pd.DataFrame(columns=[
            "marca",
            "modelo",
            "locacoes",
            "valor_contratado",
            "valor_seguros"
        ])

    print("\n--- RANKING DOS MODELOS ---")

    if resumo_modelos.empty:
        print("Nenhuma locação para analisar.")
    else:
        print(resumo_modelos.to_string(index=False))

    resumo_modelos.to_csv(
        pasta_saida / "indicadores_modelo.csv",
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    # ==================================================
    # 5. ANÁLISE MENSAL
    # ==================================================

    dados_com_data = dados.dropna(
        subset=["data_locacao"]
    ).copy()

    dados_com_data["mes"] = (
        dados_com_data["data_locacao"]
        .dt.strftime("%Y-%m")
    )

    if not dados_com_data.empty:

        resumo_mensal = dados_com_data.groupby(
            "mes",
            as_index=False
        ).agg(
            locacoes=("codigo", "count"),
            valor_contratado=("total_final", "sum"),
            valor_seguros=("seguro", "sum"),
            valor_descontos=("desconto_valor", "sum")
        )

        resumo_modelo_mes = dados_com_data.groupby(
            ["mes", "marca", "modelo"],
            as_index=False
        ).agg(
            locacoes=("codigo", "count"),
            valor_contratado=("total_final", "sum")
        )

    else:
        resumo_mensal = pd.DataFrame(columns=[
            "mes",
            "locacoes",
            "valor_contratado",
            "valor_seguros",
            "valor_descontos"
        ])

        resumo_modelo_mes = pd.DataFrame(columns=[
            "mes",
            "marca",
            "modelo",
            "locacoes",
            "valor_contratado"
        ])

    resumo_mensal.to_csv(
        pasta_saida / "indicadores_mes.csv",
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    resumo_modelo_mes.to_csv(
        pasta_saida / "indicadores_modelo_mes.csv",
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    print("\n--- RESUMO MENSAL ---")

    if resumo_mensal.empty:
        print("Nenhuma locação com data válida.")
    else:
        print(resumo_mensal.to_string(index=False))

    print("\nRelatórios gerenciais exportados!")
    print(f"Pasta: {pasta_saida}")

    return {
        "quantidade_locacoes": quantidade_locacoes,
        "total_contratado": total_contratado,
        "total_seguros": total_seguros,
        "total_descontos": total_descontos,
        "media_dias": media_dias
    }
