
"""Menu da edição de portfólio: coordena as funcionalidades.

As regras ficam em funcoes.py. Persistência, PDF, CSV, dados e ML
ficam nos seus respectivos módulos. O ponto de entrada é main.py.
"""

from pathlib import Path

import storage
import rental_service as core
from rental_service import current_datetime, return_vehicle
from csv_export import export_csv
from pdf_receipt import generate_pdf

PROJECT_DIR = Path(__file__).resolve().parent
DATABASE = PROJECT_DIR / "vehicle_rental.db"
RECEIPTS_DIR = PROJECT_DIR / "comprovantes"
REPORTS_DIR = PROJECT_DIR / "relatorios"


def run():
    storage.initialize_database(DATABASE)

    vehicles, customers, employees, rentals = (
        storage.load_state(DATABASE)
    )

    print(f"Recovered records: {len(rentals)} previous rental(s).")

    def save():
        storage.save_state(
            DATABASE, vehicles, customers, employees, rentals
        )

    while True:
        print("\n========== VEHICLE RENTAL | PORTFOLIO EDITION ==========")
        print("1 - Register vehicle")
        print("2 - Register customer")
        print("3 - Register employee")
        print("4 - View vehicle fleet")
        print("5 - List customers")
        print("6 - List employees")
        print("7 - Create rental")
        print("8 - View rental receipt")
        print("9 - Management report")
        print("10 - Return vehicle")
        print("11 - Save PDF receipt")
        print("12 - Export rentals to CSV")
        print("13 - Analyze rentals with Pandas")
        print("14 - Machine Learning experiment")
        print("15 - Web dashboard instructions")
        print("0 - Exit")

        option = input("Select an option: ").strip()

        if option == "1":
            core.register_vehicle(vehicles)
            save()

        elif option == "2":
            core.register_person(customers, "customer")
            save()

        elif option == "3":
            core.register_person(employees, "employee")
            save()

        elif option == "4":
            core.list_vehicle_fleet(vehicles)

        elif option == "5":
            core.list_people(customers, "customers")

        elif option == "6":
            core.list_people(employees, "employees")

        elif option == "7":
            previous_count = len(rentals)

            core.create_rental(
                vehicles, customers, employees, rentals
            )

            if len(rentals) > previous_count:
                rentals[max(rentals)]["rental_date"] = current_datetime()

            save()

        elif option == "8":
            core.view_receipt(
                rentals, customers, employees, vehicles
            )

        elif option == "9":
            core.generate_report(
                vehicles, customers, employees, rentals
            )

        elif option == "10":
            return_vehicle(vehicles, rentals)
            save()

        elif option == "11":
            if not rentals:
                print("No registered rentals.")
                continue

            record_id = core.read_positive_integer("Rental ID: ")

            if record_id not in rentals:
                print("Error: rental not found.")
                continue

            try:
                path = generate_pdf(
                    rentals[record_id],
                    customers,
                    employees,
                    vehicles,
                    RECEIPTS_DIR
                )
                print(f"PDF saved to: {path}")

            except ImportError:
                print("Install the required dependencies: pip install -r requirements.txt")

        elif option == "12":
            path = export_csv(
                rentals,
                customers,
                employees,
                vehicles,
                REPORTS_DIR
            )
            print(f"CSV saved to: {path}")

        elif option == "13":
            try:
                from data_analysis import analyze_csv

                path = export_csv(
                    rentals,
                    customers,
                    employees,
                    vehicles,
                    REPORTS_DIR
                )

                analyze_csv(path, REPORTS_DIR)

            except ImportError:
                print("Install the required dependencies: pip install -r requirements.txt")

            except ValueError as error:
                print(f"Data analysis error: {error}")

        elif option == "14":
            try:
                from demand_forecasting import (
                    load_history,
                    synthetic_demo,
                    forecast_demand,
                    export_experiment
                )

                print(
                    "1 - Real data (minimum 24 months) | "
                    "2 - Synthetic demonstration data"
                )

                origin = input("Select 1 or 2: ").strip()

                if origin == "2":
                    data = synthetic_demo()
                    source = "synthetic"

                elif origin == "1":
                    csv_locacoes = export_csv(
                        rentals,
                        customers,
                        employees,
                        vehicles,
                        REPORTS_DIR
                    )

                    from data_analysis import analyze_csv

                    analyze_csv(csv_locacoes, REPORTS_DIR)

                    data = load_history(
                        REPORTS_DIR / "monthly_model_indicators.csv"
                    )

                    source = "real"

                else:
                    print("Invalid option.")
                    continue

                groups = sorted(set(zip(data["brand"], data["model"])))

                if not groups:
                    print("No training history available.")
                    continue

                for number, (brand, model) in enumerate(groups, start=1):
                    print(f"{number} - {brand} {model}")

                selection = core.read_positive_integer("Model number: ")

                if selection > len(groups):
                    print("Model not found.")
                    continue

                result = forecast_demand(
                    data,
                    *groups[selection - 1],
                    source=source
                )

                print(
                    f"Source: {result.source.upper()} "
                    "(artificial data when synthetic)"
                )

                print(
                    f"Model MAE: {result.model_mae:.2f} | "
                    f"Baseline MAE: {result.baseline_mae:.2f}"
                )

                print(
                    f"Estimated demand for {result.forecast_month}: "
                    f"{result.next_month_forecast:.1f} rentals"
                )

                print(
                    "This forecast is EXPERIMENTAL, "
                    "not an operational prediction."
                )

                print(
                    f"Evaluation saved to: "
                    f"{export_experiment(result, REPORTS_DIR)}"
                )

            except (ValueError, ImportError) as error:
                print(f"Experiment unavailable: {error}")

        elif option == "15":
            print("To launch the dashboard in another terminal:")
            print("  python3 -m streamlit run dashboard.py")
            print("Install the dependencies listed in requirements.txt.")

        elif option == "0":
            save()
            print("Data saved. Goodbye!")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    run()
