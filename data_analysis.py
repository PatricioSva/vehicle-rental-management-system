
"""
PROJETO INTEGRADOR — LOCADORA DE VEÍCULOS

Módulo: Análise de Dados
Responsabilidade: leitura, tratamento e análise das locações.

Biblioteca principal: Pandas
"""

from pathlib import Path
from decimal import Decimal

import pandas as pd

from rental_service import format_currency
from csv_export import CSV_COLUMNS


# ==================================================
# 1. LEITURA E VALIDAÇÃO DOS DADOS
# ==================================================

def load_data(csv_path):

    csv_path = Path(csv_path)

    if not csv_path.exists():
        raise ValueError("CSV file not found.")

    data = pd.read_csv(
        csv_path,
        sep=";",
        encoding="utf-8-sig"
    )



    # Support historical CSV exports.
    data = data.rename(columns=CSV_COLUMNS)

    if "status" in data.columns:
        data["status"] = data["status"].replace({
            "ativa": "active",
            "devolvida": "returned"
        })

    required_columns = [
        "rental_id",
        "rental_date",
        "brand",
        "model",
        "days",
        "rental_amount",
        "insurance_amount",
        "discount_amount",
        "final_amount",
        "status"
    ]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    numeric_columns = [
        "days",
        "rental_amount",
        "insurance_amount",
        "discount_amount",
        "final_amount"
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="raise"
        )

    data["rental_date"] = pd.to_datetime(
        data["rental_date"],
        errors="coerce"
    )

    return data


# ==================================================
# 2. FORMATAÇÃO DOS INDICADORES
# ==================================================

def currency(value):
    return format_currency(Decimal(str(value)))


# ==================================================
# 3. ANÁLISE E GERAÇÃO DOS RELATÓRIOS
# ==================================================

def analyze_csv(csv_path, output_folder):

    print("\n========== DATA ANALYSIS ==========")

    output_folder = Path(output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    data = load_data(csv_path)

    # Indicadores gerais

    rental_count = len(data)

    total_contracted = data["final_amount"].sum()
    total_rental_charges = data["rental_amount"].sum()
    total_insurance = data["insurance_amount"].sum()
    total_discounts = data["discount_amount"].sum()

    average_days = (
        data["days"].mean()
        if rental_count > 0
        else 0
    )

    active_rentals = (
        data["status"].eq("active").sum()
    )

    returned_rentals = (
        data["status"].eq("returned").sum()
    )

    print("\n--- GENERAL INDICATORS ---")

    print(f"Total rentals: {rental_count}")

    print(f"Active rentals: {active_rentals}")
    print(f"Returned rentals: {returned_rentals}")

    print(f"Total rental charges: {currency(total_rental_charges)}")
    print(f"Total insurance charges: {currency(total_insurance)}")

    print(f"Total discounts: {currency(total_discounts)}")
    print(f"Total contracted amount: {currency(total_contracted)}")

    print(f"Average rental duration: {average_days:.2f} days")

    # ==================================================
    # 4. ANÁLISE POR MODELO
    # ==================================================

    if not data.empty:

        model_summary = data.groupby(
            ["brand", "model"],
            as_index=False
        ).agg(
            rentals=("rental_id", "count"),
            contracted_amount=("final_amount", "sum"),
            insurance_amount=("insurance_amount", "sum")
        )

        model_summary = model_summary.sort_values(
            "rentals",
            ascending=False
        )

    else:
        model_summary = pd.DataFrame(columns=[
            "brand",
            "model",
            "rentals",
            "contracted_amount",
            "insurance_amount"
        ])

    print("\n--- MODEL RANKINGS ---")

    if model_summary.empty:
        print("No rentals available for analysis.")
    else:
        print(model_summary.to_string(index=False))

    model_summary.to_csv(
        output_folder / "model_indicators.csv",
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    # ==================================================
    # 5. ANÁLISE MENSAL
    # ==================================================

    dated_data = data.dropna(
        subset=["rental_date"]
    ).copy()

    dated_data["month"] = (
        dated_data["rental_date"]
        .dt.strftime("%Y-%m")
    )

    if not dated_data.empty:

        monthly_summary = dated_data.groupby(
            "month",
            as_index=False
        ).agg(
            rentals=("rental_id", "count"),
            contracted_amount=("final_amount", "sum"),
            insurance_amount=("insurance_amount", "sum"),
            discount_amount=("discount_amount", "sum")
        )

        monthly_model_summary = dated_data.groupby(
            ["month", "brand", "model"],
            as_index=False
        ).agg(
            rentals=("rental_id", "count"),
            contracted_amount=("final_amount", "sum")
        )

    else:
        monthly_summary = pd.DataFrame(columns=[
            "month",
            "rentals",
            "contracted_amount",
            "insurance_amount",
            "discount_amount"
        ])

        monthly_model_summary = pd.DataFrame(columns=[
            "month",
            "brand",
            "model",
            "rentals",
            "contracted_amount"
        ])

    monthly_summary.to_csv(
        output_folder / "monthly_indicators.csv",
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    monthly_model_summary.to_csv(
        output_folder / "monthly_model_indicators.csv",
        sep=";",
        index=False,
        encoding="utf-8-sig"
    )

    print("\n--- MONTHLY SUMMARY ---")

    if monthly_summary.empty:
        print("No rentals with valid dates.")
    else:
        print(monthly_summary.to_string(index=False))

    print("\nManagement reports exported!")
    print(f"Folder: {output_folder}")

    return {
        "quantidade_locacoes": rental_count,
        "total_contratado": total_contracted,
        "total_seguros": total_insurance,
        "total_descontos": total_discounts,
        "media_dias": average_days
    }
