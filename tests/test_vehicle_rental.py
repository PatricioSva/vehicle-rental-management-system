
"""Testes automatizados do Projeto Integrador — Locadora."""

import csv
import tempfile
import unittest

from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import storage
import rental_service
from csv_export import export_csv


class TestVehicleRental(unittest.TestCase):

    def setUp(self):
        """Prepara registros fictícios para cada teste."""

        self.vehicles = {
            101: {
                "id": 101,
                "brand": "Fiat",
                "model": "Argo",
                "quantity": 2,
                "rental_amount": Decimal("100.00"),
                "license_plates": ["ABC1D23", "DEF4G56"],
                "available_plates": ["ABC1D23", "DEF4G56"]
            }
        }

        self.customers = {
            1: {"id": 1, "name": "Test Customer"}
        }

        self.employees = {
            1: {"id": 1, "name": "Test Employee"}
        }

        self.rentals = {}

    def create_test_rental(self, days=16):
        """Simula uma locação usando os cadastros fictícios."""

        inputs = ["1", "1", "101", str(days)]

        with patch("builtins.input", side_effect=inputs):
            rental_service.create_rental(
                self.vehicles,
                self.customers,
                self.employees,
                self.rentals
            )

    # =============================================
    # 1. TESTES DOS CÁLCULOS
    # =============================================

    def test_rental_amount(self):
        result = rental_service.calculate_rental(
            Decimal("100.00"), 16
        )

        self.assertEqual(
            result["rental_amount"],
            Decimal("1600.00")
        )

    def test_insurance_amount(self):
        result = rental_service.calculate_rental(
            Decimal("100.00"), 16
        )

        self.assertEqual(
            result["insurance_amount"],
            Decimal("400.00")
        )

    def test_duration_discounts(self):

        cases = [
            (5, "0.00"),
            (6, "0.05"),
            (15, "0.05"),
            (16, "0.10"),
            (30, "0.10"),
            (31, "0.20")
        ]

        for days, rate in cases:
            with self.subTest(days=days):
                result = rental_service.calculate_rental(
                    Decimal("100.00"), days
                )

                self.assertEqual(
                    result["discount_rate"],
                    Decimal(rate)
                )

    def test_final_amount(self):
        result = rental_service.calculate_rental(
            Decimal("100.00"), 16
        )

        self.assertEqual(
            result["final_amount"],
            Decimal("1800.00")
        )

    def test_discount_without_insurance(self):
        result = rental_service.calculate_rental(
            Decimal("100.00"),
            16,
            discount_includes_insurance=False
        )

        self.assertEqual(
            result["final_amount"],
            Decimal("1840.00")
        )

    # =============================================
    # 2. TESTES DOS CADASTROS
    # =============================================

    def test_registered_customer(self):
        self.assertIn(1, self.customers)

        self.assertEqual(
            self.customers[1]["name"],
            "Test Customer"
        )

    def test_duplicate_license_plate(self):
        self.assertTrue(
            rental_service.license_plate_exists(
                self.vehicles, "ABC1D23"
            )
        )

        self.assertFalse(
            rental_service.license_plate_exists(
                self.vehicles, "XYZ9A99"
            )
        )

    def test_license_plate_validation(self):
        with patch(
            "builtins.input",
            side_effect=["1234567", "ABC1D23"]
        ):
            license_plate = rental_service.read_license_plate("Placa: ")

        self.assertEqual(license_plate, "ABC1D23")

    # =============================================
    # 3. TESTES DAS LOCAÇÕES
    # =============================================

    def test_create_rental(self):
        self.create_test_rental()

        self.assertEqual(len(self.rentals), 1)

        self.assertEqual(
            self.rentals[1]["status"],
            "active"
        )

    def test_availability_reduction(self):
        self.create_test_rental()

        self.assertEqual(
            len(self.vehicles[101]["available_plates"]),
            1
        )

    def test_vehicle_return(self):
        self.create_test_rental()

        with patch("builtins.input", return_value="1"):
            result = rental_service.return_vehicle(
                self.vehicles, self.rentals
            )

        self.assertTrue(result)

        self.assertEqual(
            self.rentals[1]["status"],
            "returned"
        )

        self.assertEqual(
            len(self.vehicles[101]["available_plates"]),
            2
        )

    def test_prevent_duplicate_return(self):
        self.create_test_rental()

        with patch("builtins.input", return_value="1"):
            rental_service.return_vehicle(
                self.vehicles, self.rentals
            )

            second_return = rental_service.return_vehicle(
                self.vehicles, self.rentals
            )

        self.assertFalse(second_return)

        self.assertEqual(
            len(self.vehicles[101]["available_plates"]),
            2
        )

    # =============================================
    # 4. TESTE DO SQLITE
    # =============================================

    def test_sqlite_persistence(self):
        self.create_test_rental()

        with tempfile.TemporaryDirectory() as folder:
            database = Path(folder) / "teste_locadora.db"

            storage.initialize_database(database)

            storage.save_state(
                database,
                self.vehicles,
                self.customers,
                self.employees,
                self.rentals
            )

            vehicles, customers, employees, rentals = (
                storage.load_state(database)
            )

            self.assertEqual(len(rentals), 1)

            self.assertEqual(
                customers[1]["name"],
                "Test Customer"
            )

            self.assertEqual(
                len(vehicles[101]["available_plates"]),
                1
            )

    # =============================================
    # 5. TESTE DO CSV
    # =============================================

    def test_csv_export(self):
        self.create_test_rental()

        with tempfile.TemporaryDirectory() as folder:
            destination = export_csv(
                self.rentals,
                self.customers,
                self.employees,
                self.vehicles,
                Path(folder)
            )

            self.assertTrue(destination.exists())

            with destination.open(
                encoding="utf-8-sig",
                newline=""
            ) as file:

                rows = list(
                    csv.DictReader(file, delimiter=";")
                )

            self.assertEqual(len(rows), 1)

            self.assertEqual(
                rows[0]["final_amount"],
                "1800.00"
            )


if __name__ == "__main__":
    unittest.main()
