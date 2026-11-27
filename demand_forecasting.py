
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


FEATURES = [
    "month_number",
    "trend",
    "lag1",
    "lag2",
    "lag3",
    "rolling_mean_3",
]


# ==================================================
# 1. RESULTADOS DO EXPERIMENTO
# ==================================================

@dataclass
class ForecastResult:
    source: str
    brand: str
    model: str
    model_mae: float
    baseline_mae: float
    forecast_month: str
    next_month_forecast: float
    evaluation: pd.DataFrame


# ==================================================
# 2. DADOS FICTÍCIOS PARA DEMONSTRAÇÃO
# ==================================================

def synthetic_demo():
    """Gera 42 meses de dados artificiais por modelo."""

    generator = np.random.default_rng(42)

    months = pd.date_range(
        start="2023-01-01",
        periods=42,
        freq="MS"
    )

    models = [
        ("Fiat", "Argo", 13),
        ("Chevrolet", "Onix", 11),
        ("Hyundai", "HB20", 9),
    ]

    records = []

    for brand, model, initial_mean in models:

        for index, month in enumerate(months):

            seasonality = 2 * np.sin(
                2 * np.pi * (month.month - 1) / 12
            )

            trend = index * 0.10

            expected_count = max(
                1,
                initial_mean + seasonality + trend
            )

            quantity = int(
                generator.poisson(expected_count)
            )

            records.append({
                "month": month,
                "brand": brand,
                "model": model,
                "rentals": quantity
            })

    return pd.DataFrame(records)


# ==================================================
# 3. LEITURA DOS DADOS HISTÓRICOS
# ==================================================

def load_history(csv_path):
    """Carrega o histórico exportado pelo Pandas."""

    path = Path(csv_path)

    if not path.is_file():
        raise ValueError("Historical CSV file not found.")

    data = pd.read_csv(
        path,
        sep=";",
        encoding="utf-8-sig"
    )

    columns = ["month", "brand", "model", "rentals"]

    if not set(columns).issubset(data.columns):
        raise ValueError(
            "Historical data is missing required columns."
        )

    data = data[columns].copy()

    data["month"] = pd.to_datetime(
        data["month"],
        errors="coerce"
    )

    data["rentals"] = pd.to_numeric(
        data["rentals"],
        errors="coerce"
    )

    if data.isna().any().any():
        raise ValueError("Historical data contains invalid values.")

    if (
        (data["rentals"] < 0).any()
        or (data["rentals"] % 1 != 0).any()
    ):
        raise ValueError(
            "Rental counts must be nonnegative integers."
        )

    return data


# ==================================================
# 4. PREPARAÇÃO DOS ATRIBUTOS
# ==================================================

def prepare_features(series):
    """Transforma o histórico em dados para treinamento."""

    table = series.copy()

    table["month_number"] = table["month"].dt.month

    table["trend"] = np.arange(len(table))

    for lag in (1, 2, 3):
        table[f"lag{lag}"] = (
            table["rentals"].shift(lag)
        )

    table["rolling_mean_3"] = (
        table["rentals"]
        .shift(1)
        .rolling(3)
        .mean()
    )

    return table.dropna().reset_index(drop=True)


# ==================================================
# 5. TREINAMENTO E PREVISÃO
# ==================================================

def forecast_demand(data, brand, model, source="real"):
    """Treina, avalia e produz uma previsão experimental."""

    series = data.loc[
        (data["brand"] == brand)
        & (data["model"] == model),
        ["month", "rentals"]
    ].copy()

    if series.empty:
        raise ValueError("No historical data available for this model.")

    series["month"] = pd.to_datetime(
        series["month"],
        errors="coerce"
    )

    series["rentals"] = pd.to_numeric(
        series["rentals"],
        errors="coerce"
    )

    if series.isna().any().any():
        raise ValueError("Historical data contains invalid values.")

    if (
        (series["rentals"] < 0).any()
        or (series["rentals"] % 1 != 0).any()
    ):
        raise ValueError("Invalid historical rental counts.")

    series["month"] = (
        series["month"].dt.to_period("M").dt.to_timestamp()
    )

    series = (
        series.groupby("month", as_index=False)["rentals"]
        .sum()
        .sort_values("month")
        .reset_index(drop=True)
    )

    # Verificar continuidade do histórico.
    expected_months = pd.period_range(
        series["month"].min(),
        series["month"].max(),
        freq="M"
    )

    if len(series) != len(expected_months):
        raise ValueError(
            "Some months are missing from the historical data. "
            "Missing months cannot safely be treated as zero."
        )

    if len(series) < 24:
        raise ValueError(
            "At least 24 months of historical data are required "
            "for this experiment."
        )

    table = prepare_features(series)

    # Reservar os últimos seis meses para avaliação.
    training = table.iloc[:-6].copy()
    testing = table.iloc[-6:].copy()

    ml_model = RandomForestRegressor(
        n_estimators=120,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=1
    )

    ml_model.fit(
        training[FEATURES],
        training["rentals"]
    )

    predictions = np.maximum(
        0,
        ml_model.predict(testing[FEATURES])
    )

    # Referência simples: repetir o mês anterior.
    baseline = testing["lag1"].to_numpy()

    ml_mae = mean_absolute_error(
        testing["rentals"],
        predictions
    )

    baseline_mae = mean_absolute_error(
        testing["rentals"],
        baseline
    )

    evaluation = pd.DataFrame({
        "month": testing["month"].dt.strftime("%Y-%m"),
        "actual": testing["rentals"].to_numpy(),
        "ml_prediction": np.round(predictions, 2),
        "baseline_prediction": baseline
    })

    evaluation["ml_error"] = abs(
        evaluation["actual"] - evaluation["ml_prediction"]
    )

    evaluation["baseline_error"] = abs(
        evaluation["actual"]
        - evaluation["baseline_prediction"]
    )

    # Treinar novamente com todo o histórico conhecido.
    ml_model.fit(
        table[FEATURES],
        table["rentals"]
    )

    next_date = (
        series["month"].iloc[-1] + pd.offsets.MonthBegin(1)
    )

    next_record = pd.DataFrame([{
        "month_number": next_date.month,
        "trend": len(series),
        "lag1": series["rentals"].iloc[-1],
        "lag2": series["rentals"].iloc[-2],
        "lag3": series["rentals"].iloc[-3],
        "rolling_mean_3": series["rentals"].iloc[-3:].mean()
    }])

    future_prediction = max(
        0,
        float(ml_model.predict(next_record[FEATURES])[0])
    )

    return ForecastResult(
        source=source,
        brand=brand,
        model=model,
        model_mae=float(ml_mae),
        baseline_mae=float(baseline_mae),
        forecast_month=next_date.strftime("%Y-%m"),
        next_month_forecast=future_prediction,
        evaluation=evaluation
    )


# ==================================================
# 6. EXPORTAÇÃO DOS RESULTADOS
# ==================================================

def export_experiment(result, output_folder):
    """Salva a comparação das previsões em CSV."""

    folder = Path(output_folder)
    folder.mkdir(parents=True, exist_ok=True)

    name = f"{result.brand}_{result.model}"

    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"[^a-zA-Z0-9]+", "_", name).lower()

    destination = folder / f"ml_experiment_{name}.csv"

    result.evaluation.to_csv(
        destination,
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    return destination
