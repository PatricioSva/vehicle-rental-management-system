
"""
PROJETO INTEGRADOR — LOCADORA DE VEÍCULOS

Módulo: Machine Learning
Objetivo: estudar previsão mensal de locações por modelo.

O experimento utiliza Random Forest e compara suas
previsões com um modelo simples de referência.

IMPORTANTE:
Dados sintéticos não representam resultados comerciais reais.
"""

from dataclasses import dataclass
from pathlib import Path
import re
import unicodedata

import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error


ATRIBUTOS = [
    "mes_num",
    "tendencia",
    "lag1",
    "lag2",
    "lag3",
    "media3",
]


# ==================================================
# 1. RESULTADOS DO EXPERIMENTO
# ==================================================

@dataclass
class ResultadoPrevisao:
    fonte: str
    marca: str
    modelo: str
    mae_modelo: float
    mae_baseline: float
    mes_previsto: str
    previsao_proximo_mes: float
    avaliacao: pd.DataFrame


# ==================================================
# 2. DADOS FICTÍCIOS PARA DEMONSTRAÇÃO
# ==================================================

def demonstracao_sintetica():
    """Gera 42 meses de dados artificiais por modelo."""

    gerador = np.random.default_rng(42)

    meses = pd.date_range(
        start="2023-01-01",
        periods=42,
        freq="MS"
    )

    modelos = [
        ("Fiat", "Argo", 13),
        ("Chevrolet", "Onix", 11),
        ("Hyundai", "HB20", 9),
    ]

    registros = []

    for marca, modelo, media_inicial in modelos:

        for indice, mes in enumerate(meses):

            sazonalidade = 2 * np.sin(
                2 * np.pi * (mes.month - 1) / 12
            )

            tendencia = indice * 0.10

            quantidade_esperada = max(
                1,
                media_inicial + sazonalidade + tendencia
            )

            quantidade = int(
                gerador.poisson(quantidade_esperada)
            )

            registros.append({
                "mes": mes,
                "marca": marca,
                "modelo": modelo,
                "locacoes": quantidade
            })

    return pd.DataFrame(registros)


# ==================================================
# 3. LEITURA DOS DADOS HISTÓRICOS
# ==================================================

def carregar_historico(caminho_csv):
    """Carrega o histórico exportado pelo Pandas."""

    caminho = Path(caminho_csv)

    if not caminho.is_file():
        raise ValueError("Histórico CSV não encontrado.")

    dados = pd.read_csv(
        caminho,
        sep=";",
        encoding="utf-8-sig"
    )

    colunas = ["mes", "marca", "modelo", "locacoes"]

    if not set(colunas).issubset(dados.columns):
        raise ValueError(
            "O histórico não possui as colunas necessárias."
        )

    dados = dados[colunas].copy()

    dados["mes"] = pd.to_datetime(
        dados["mes"],
        errors="coerce"
    )

    dados["locacoes"] = pd.to_numeric(
        dados["locacoes"],
        errors="coerce"
    )

    if dados.isna().any().any():
        raise ValueError("O histórico contém dados inválidos.")

    if (
        (dados["locacoes"] < 0).any()
        or (dados["locacoes"] % 1 != 0).any()
    ):
        raise ValueError(
            "As quantidades de locações devem ser inteiras e não negativas."
        )

    return dados


# ==================================================
# 4. PREPARAÇÃO DOS ATRIBUTOS
# ==================================================

def preparar_atributos(serie):
    """Transforma o histórico em dados para treinamento."""

    tabela = serie.copy()

    tabela["mes_num"] = tabela["mes"].dt.month

    tabela["tendencia"] = np.arange(len(tabela))

    for atraso in (1, 2, 3):
        tabela[f"lag{atraso}"] = (
            tabela["locacoes"].shift(atraso)
        )

    tabela["media3"] = (
        tabela["locacoes"]
        .shift(1)
        .rolling(3)
        .mean()
    )

    return tabela.dropna().reset_index(drop=True)


# ==================================================
# 5. TREINAMENTO E PREVISÃO
# ==================================================

def prever_demanda(dados, marca, modelo, fonte="real"):
    """Treina, avalia e produz uma previsão experimental."""

    serie = dados.loc[
        (dados["marca"] == marca)
        & (dados["modelo"] == modelo),
        ["mes", "locacoes"]
    ].copy()

    if serie.empty:
        raise ValueError("Modelo sem histórico disponível.")

    serie["mes"] = pd.to_datetime(
        serie["mes"],
        errors="coerce"
    )

    serie["locacoes"] = pd.to_numeric(
        serie["locacoes"],
        errors="coerce"
    )

    if serie.isna().any().any():
        raise ValueError("Histórico contém valores inválidos.")

    if (
        (serie["locacoes"] < 0).any()
        or (serie["locacoes"] % 1 != 0).any()
    ):
        raise ValueError("Quantidades inválidas no histórico.")

    serie["mes"] = (
        serie["mes"].dt.to_period("M").dt.to_timestamp()
    )

    serie = (
        serie.groupby("mes", as_index=False)["locacoes"]
        .sum()
        .sort_values("mes")
        .reset_index(drop=True)
    )

    # Verificar continuidade do histórico.
    meses_esperados = pd.period_range(
        serie["mes"].min(),
        serie["mes"].max(),
        freq="M"
    )

    if len(serie) != len(meses_esperados):
        raise ValueError(
            "Existem meses ausentes no histórico. "
            "Não é seguro interpretá-los automaticamente como zero."
        )

    if len(serie) < 24:
        raise ValueError(
            "São necessários pelo menos 24 meses de histórico "
            "para este experimento."
        )

    tabela = preparar_atributos(serie)

    # Reservar os últimos seis meses para avaliação.
    treino = tabela.iloc[:-6].copy()
    teste = tabela.iloc[-6:].copy()

    modelo_ml = RandomForestRegressor(
        n_estimators=120,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=1
    )

    modelo_ml.fit(
        treino[ATRIBUTOS],
        treino["locacoes"]
    )

    previsoes = np.maximum(
        0,
        modelo_ml.predict(teste[ATRIBUTOS])
    )

    # Referência simples: repetir o mês anterior.
    referencia = teste["lag1"].to_numpy()

    mae_ml = mean_absolute_error(
        teste["locacoes"],
        previsoes
    )

    mae_ref = mean_absolute_error(
        teste["locacoes"],
        referencia
    )

    avaliacao = pd.DataFrame({
        "mes": teste["mes"].dt.strftime("%Y-%m"),
        "observado": teste["locacoes"].to_numpy(),
        "previsao_ml": np.round(previsoes, 2),
        "previsao_referencia": referencia
    })

    avaliacao["erro_ml"] = abs(
        avaliacao["observado"] - avaliacao["previsao_ml"]
    )

    avaliacao["erro_referencia"] = abs(
        avaliacao["observado"]
        - avaliacao["previsao_referencia"]
    )

    # Treinar novamente com todo o histórico conhecido.
    modelo_ml.fit(
        tabela[ATRIBUTOS],
        tabela["locacoes"]
    )

    proxima_data = (
        serie["mes"].iloc[-1] + pd.offsets.MonthBegin(1)
    )

    proximo_registro = pd.DataFrame([{
        "mes_num": proxima_data.month,
        "tendencia": len(serie),
        "lag1": serie["locacoes"].iloc[-1],
        "lag2": serie["locacoes"].iloc[-2],
        "lag3": serie["locacoes"].iloc[-3],
        "media3": serie["locacoes"].iloc[-3:].mean()
    }])

    previsao_futura = max(
        0,
        float(modelo_ml.predict(proximo_registro[ATRIBUTOS])[0])
    )

    return ResultadoPrevisao(
        fonte=fonte,
        marca=marca,
        modelo=modelo,
        mae_modelo=float(mae_ml),
        mae_baseline=float(mae_ref),
        mes_previsto=proxima_data.strftime("%Y-%m"),
        previsao_proximo_mes=previsao_futura,
        avaliacao=avaliacao
    )


# ==================================================
# 6. EXPORTAÇÃO DOS RESULTADOS
# ==================================================

def exportar_experimento(resultado, pasta_saida):
    """Salva a comparação das previsões em CSV."""

    pasta = Path(pasta_saida)
    pasta.mkdir(parents=True, exist_ok=True)

    nome = f"{resultado.marca}_{resultado.modelo}"

    nome = unicodedata.normalize("NFKD", nome)
    nome = nome.encode("ascii", "ignore").decode("ascii")
    nome = re.sub(r"[^a-zA-Z0-9]+", "_", nome).lower()

    destino = pasta / f"experimento_ml_{nome}.csv"

    resultado.avaliacao.to_csv(
        destino,
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    return destino
