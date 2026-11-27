
"""Export rental records to CSV.

Detailed records contain customer names and license plates.
Keep generated files private.
"""

import csv
from pathlib import Path


CSV_COLUMNS = {
    "codigo": "rental_id",
    "data_locacao": "rental_date",
    "data_devolucao": "return_date",
    "cliente": "customer",
    "colaborador": "employee",
    "marca": "brand",
    "modelo": "model",
    "placa": "license_plate",
    "dias": "days",
    "diaria": "daily_rate",
    "aluguel": "rental_amount",
    "seguro": "insurance_amount",
    "total_bruto": "gross_total",
    "desconto_percentual": "discount_percentage",
    "desconto_valor": "discount_amount",
    "total_final": "final_amount",
    "situacao": "status",
}


def export_csv(rentals, customers, employees, vehicles, folder):
    """Export rental transactions for reporting and analysis."""

    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)

    destination = folder / "rentals.csv"

    with destination.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(CSV_COLUMNS.values()),
            delimiter=";"
        )

        writer.writeheader()

        for rental in rentals.values():

            vehicle = vehicles[rental["vehicle_id"]]

            writer.writerow({
                "rental_id": rental["id"],

                "rental_date":
                    rental.get("rental_date") or "",

                "return_date":
                    rental.get("return_date") or "",

                "customer": customers[
                    rental["customer_id"]
                ]["name"],

                "employee": employees[
                    rental["employee_id"]
                ]["name"],

                "brand": vehicle["brand"],

                "model": vehicle["model"],

                "license_plate": rental["license_plate"],

                "days": rental["days"],

                "daily_rate":
                    str(rental["daily_rate"]),

                "rental_amount":
                    str(rental["rental_amount"]),

                "insurance_amount":
                    str(rental["insurance_amount"]),

                "gross_total":
                    str(rental["gross_total"]),

                "discount_percentage":
                    str(rental["discount_rate"] * 100),

                "discount_amount":
                    str(rental["discount_amount"]),

                "final_amount":
                    str(rental["final_amount"]),

                "status": {
                    "active": "active",
                    "returned": "returned"
                }[rental["status"]]
            })

    return destination
