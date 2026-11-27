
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

from data_analysis import load_data
from rental_service import format_currency


# ==================================================
# 1. CONFIGURAÇÃO
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent
REPORTS_DIR = PROJECT_DIR / "relatorios"
CSV_FILE = REPORTS_DIR / "rentals.csv"

st.set_page_config(
    page_title="Vehicle Rental | Dashboard",
    page_icon="🚗",
    layout="wide"
)


def currency(value):
    return format_currency(Decimal(str(value)))


# ==================================================
# 2. CABEÇALHO
# ==================================================

st.title("🚗 Vehicle Rental Management")
st.subheader("Management Dashboard")

st.caption(
    "Academic Project | Computer Science | UNIESP"
)

st.divider()


# ==================================================
# 3. CARREGAMENTO DOS DADOS
# ==================================================

if not CSV_FILE.exists():

    st.warning(
        "No rental report was found."
    )

    st.info(
        "Run the main application and select option "
        "12 or 13 to generate CSV files."
    )

    st.stop()


try:
    data = load_data(CSV_FILE)

except (ValueError, OSError, pd.errors.ParserError) as error:

    st.error(f"Unable to load data: {error}")
    st.stop()


if data.empty:

    st.info(
        "The file exists, but there are no rental records "
        "available for analysis."
    )

    st.stop()


# ==================================================
# 4. FILTROS INTERATIVOS
# ==================================================

st.sidebar.header("Filters")

brands = sorted(data["brand"].dropna().unique().tolist())

selected_brand = st.sidebar.selectbox(
    "Brand",
    ["All"] + brands
)

filtered_data = data.copy()

if selected_brand != "All":
    filtered_data = filtered_data[
        filtered_data["brand"] == selected_brand
    ]

models = sorted(
    filtered_data["model"].dropna().unique().tolist()
)

selected_model = st.sidebar.selectbox(
    "Model",
    ["All"] + models
)

if selected_model != "All":
    filtered_data = filtered_data[
        filtered_data["model"] == selected_model
    ]

selected_status = st.sidebar.selectbox(
    "Status",
    ["All", "active", "returned"]
)

if selected_status != "All":
    filtered_data = filtered_data[
        filtered_data["status"] == selected_status
    ]


# ==================================================
# 5. INDICADORES GERAIS
# ==================================================

st.header("Key Performance Indicators")

total_rentals = len(filtered_data)

contracted_amount = filtered_data["final_amount"].sum()

total_insurance = filtered_data["insurance_amount"].sum()

total_discounts = filtered_data["discount_amount"].sum()

average_days = (
    filtered_data["days"].mean()
    if total_rentals > 0
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Rentals",
    total_rentals
)

col2.metric(
    "Contracted Amount",
    currency(contracted_amount)
)

col3.metric(
    "Total Insurance",
    currency(total_insurance)
)

col4.metric(
    "Total Discounts",
    currency(total_discounts)
)

st.metric(
    "Average Rental Duration",
    f"{average_days:.1f} days"
)

st.caption(
    "Contracted amounts do not necessarily "
    "represent payments received."
)

st.divider()


# ==================================================
# 6. RANKING DOS VEÍCULOS
# ==================================================

st.header("Vehicle Model Rankings")

if not filtered_data.empty:

    ranking = filtered_data.groupby(
        ["brand", "model"],
        as_index=False
    ).agg(
        rentals=("rental_id", "count"),
        contracted_amount=("final_amount", "sum")
    )

    ranking = ranking.sort_values(
        "rentals",
        ascending=False
    )

    ranking["vehicle"] = (
        ranking["brand"] + " " + ranking["model"]
    )

    st.bar_chart(
        ranking.set_index("vehicle")["rentals"]
    )

    st.dataframe(
        ranking[
            ["brand", "model", "rentals", "contracted_amount"]
        ],
        hide_index=True,
        use_container_width=True
    )

else:
    ranking = pd.DataFrame()

    st.info(
        "No rentals match the selected filters."
    )

st.divider()


# ==================================================
# 7. EVOLUÇÃO MENSAL
# ==================================================

st.header("Monthly Trends")

monthly_data = filtered_data.dropna(
    subset=["rental_date"]
).copy()

if not monthly_data.empty:

    monthly_data["month"] = (
        monthly_data["rental_date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly_summary = monthly_data.groupby(
        "month",
        as_index=False
    ).agg(
        rentals=("rental_id", "count"),
        contracted_amount=("final_amount", "sum")
    )

    left, right = st.columns(2)

    with left:

        st.subheader("Number of Rentals")

        st.line_chart(
            monthly_summary.set_index("month")["rentals"]
        )

    with right:

        st.subheader("Monthly Contracted Amount")

        st.line_chart(
            monthly_summary.set_index("month")["contracted_amount"]
        )

    st.caption(
        "Charts display months with recorded transactions. "
        "Missing months are not automatically treated as zero."
    )

else:

    st.info(
        "No valid dates available for monthly analysis."
    )

st.divider()


# ==================================================
# 8. SITUAÇÃO DAS LOCAÇÕES
# ==================================================

st.header("Rental Contract Status")

statuses = (
    filtered_data["status"]
    .value_counts()
)

if not statuses.empty:

    st.bar_chart(statuses)

else:

    st.info("No rental contracts to display.")


# ==================================================
# 9. RESULTADOS DO MACHINE LEARNING
# ==================================================

st.divider()
st.header("Machine Learning Experiment")

ml_files = sorted(
    REPORTS_DIR.glob("ml_experiment_*.csv")
)

if ml_files:

    selected_file = st.selectbox(
        "Select an experiment",
        ml_files,
        format_func=lambda path: path.stem
    )

    try:
        predictions = pd.read_csv(
            selected_file,
            sep=";",
            encoding="utf-8-sig"
        )

        ml_columns = [
            "month",
            "actual",
            "ml_prediction",
            "baseline_prediction"
        ]

        if not set(ml_columns).issubset(predictions.columns):
            st.warning(
                "The file is missing expected columns."
            )

        else:
            for column in ml_columns[1:]:
                predictions[column] = pd.to_numeric(
                    predictions[column],
                    errors="coerce"
                )

            predictions = (
                predictions.dropna(subset=ml_columns)
                .sort_values("month")
            )

            if not predictions.empty:

                st.line_chart(
                    predictions.set_index("month")[
                        [
                            "actual",
                            "ml_prediction",
                            "baseline_prediction"
                        ]
                    ]
                )

                st.dataframe(
                    predictions,
                    hide_index=True,
                    use_container_width=True
                )

            else:
                st.warning(
                    "No valid predictions in this file."
                )

    except (ValueError, OSError, pd.errors.ParserError) as error:
        st.error(f"Error loading experiment: {error}")

else:

    st.info(
        "No experiment found. "
        "Select option 14 in the main application."
    )

st.caption(
    "ML experiments are educational and "
    "do not constitute validated commercial forecasts."
)


# ==================================================
# 10. EXPORTAÇÃO DOS INDICADORES
# ==================================================

st.divider()
st.header("Export Indicators")

if not ranking.empty:

    export_file = ranking.to_csv(
        sep=";",
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Download Model Rankings (CSV)",
        data=export_file,
        file_name="model_rankings.csv",
        mime="text/csv"
    )

st.caption(
    "This dashboard displays aggregated data and does not expose "
    "customer names or vehicle license plates."
)

st.success("Dashboard loaded successfully!")
