
"""Persistência relacional da locadora em SQLite (biblioteca padrão)."""

from contextlib import closing
from decimal import Decimal
from pathlib import Path
import sqlite3


# ==================================================
# 1. CONEXÃO COM O BANCO DE DADOS
# ==================================================

def connect(path):
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ==================================================
# 2. CRIAÇÃO DAS TABELAS
# ==================================================

def initialize_database(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    with closing(connect(path)) as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY,
                brand TEXT NOT NULL,
                model TEXT NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                rental_amount TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS license_plates (
                license_plate TEXT PRIMARY KEY,
                vehicle_id INTEGER NOT NULL
                    REFERENCES vehicles(id),
                available INTEGER NOT NULL CHECK (available IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS rentals (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES customers(id),
                employee_id INTEGER NOT NULL REFERENCES employees(id),
                vehicle_id INTEGER NOT NULL REFERENCES vehicles(id),
                license_plate TEXT NOT NULL REFERENCES license_plates(license_plate),
                days INTEGER NOT NULL CHECK (days > 0),
                daily_rate TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('active', 'returned')),
                rental_amount TEXT NOT NULL,
                insurance_amount TEXT NOT NULL,
                gross_total TEXT NOT NULL,
                discount_rate TEXT NOT NULL,
                discount_amount TEXT NOT NULL,
                final_amount TEXT NOT NULL,
                rental_date TEXT,
                return_date TEXT
            );
        """)

        connection.commit()


# ==================================================
# 3. SALVAR OS DADOS
# ==================================================

def save_state(path, vehicles, customers, employees, rentals):
    """Grava os cadastros e operações numa única transação."""

    with closing(connect(path)) as connection:
        with connection:

            # Salvar veículos e placas
            for vehicle in vehicles.values():
                connection.execute("""
                    INSERT INTO vehicles (
                        id, brand, model, quantity, rental_amount
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        brand=excluded.brand,
                        model=excluded.model,
                        quantity=excluded.quantity,
                        rental_amount=excluded.rental_amount
                """, (
                    vehicle["id"],
                    vehicle["brand"],
                    vehicle["model"],
                    vehicle["quantity"],
                    str(vehicle["rental_amount"])
                ))

                for license_plate in vehicle["license_plates"]:
                    connection.execute("""
                        INSERT INTO license_plates (
                            license_plate, vehicle_id, available
                        )
                        VALUES (?, ?, ?)
                        ON CONFLICT(license_plate) DO UPDATE SET
                            vehicle_id=excluded.vehicle_id,
                            available=excluded.available
                    """, (
                        license_plate,
                        vehicle["id"],
                        int(license_plate in vehicle["available_plates"])
                    ))

            # Salvar clientes
            for customer in customers.values():
                connection.execute("""
                    INSERT INTO customers (id, name)
                    VALUES (?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name=excluded.name
                """, (
                    customer["id"],
                    customer["name"]
                ))

            # Salvar colaboradores
            for employee in employees.values():
                connection.execute("""
                    INSERT INTO employees (id, name)
                    VALUES (?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        name=excluded.name
                """, (
                    employee["id"],
                    employee["name"]
                ))

            # Salvar locações
            for rental in rentals.values():
                connection.execute("""
                    INSERT INTO rentals (
                        id,
                        customer_id,
                        employee_id,
                        vehicle_id,
                        license_plate,
                        days,
                        daily_rate,
                        status,
                        rental_amount,
                        insurance_amount,
                        gross_total,
                        discount_rate,
                        discount_amount,
                        final_amount,
                        rental_date,
                        return_date
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        status=excluded.status,
                        return_date=excluded.return_date
                """, (
                    rental["id"],
                    rental["customer_id"],
                    rental["employee_id"],
                    rental["vehicle_id"],
                    rental["license_plate"],
                    rental["days"],
                    str(rental["daily_rate"]),
                    {"active": "active", "returned": "returned"}[rental["status"]],
                    str(rental["rental_amount"]),
                    str(rental["insurance_amount"]),
                    str(rental["gross_total"]),
                    str(rental["discount_rate"]),
                    str(rental["discount_amount"]),
                    str(rental["final_amount"]),
                    rental.get("rental_date"),
                    rental.get("return_date")
                ))


# ==================================================
# 4. RECUPERAR OS DADOS
# ==================================================

def load_state(path):

    vehicles = {}
    customers = {}
    employees = {}
    rentals = {}

    with closing(connect(path)) as connection:

        # Recuperar veículos
        for row in connection.execute(
            "SELECT id AS id, brand AS brand, model AS model, quantity AS quantity, rental_amount AS rental_amount FROM vehicles ORDER BY id"
        ):
            record_id = row["id"]

            vehicles[record_id] = {
                "id": record_id,
                "brand": row["brand"],
                "model": row["model"],
                "quantity": row["quantity"],
                "rental_amount": Decimal(row["rental_amount"]),
                "license_plates": [],
                "available_plates": []
            }

        # Recuperar placas
        for row in connection.execute(
            "SELECT license_plate AS license_plate, vehicle_id AS vehicle_id, available AS available FROM license_plates ORDER BY rowid"
        ):
            vehicle = vehicles[row["vehicle_id"]]
            vehicle["license_plates"].append(row["license_plate"])

            if row["available"]:
                vehicle["available_plates"].append(row["license_plate"])

        # Recuperar clientes
        for row in connection.execute(
            "SELECT id AS id, name AS name FROM customers ORDER BY id"
        ):
            customers[row["id"]] = dict(row)

        # Recuperar colaboradores
        for row in connection.execute(
            "SELECT id AS id, name AS name FROM employees ORDER BY id"
        ):
            employees[row["id"]] = dict(row)

        # Recuperar locações
        monetary_fields = (
            "daily_rate",
            "rental_amount",
            "insurance_amount",
            "gross_total",
            "discount_rate",
            "discount_amount",
            "final_amount"
        )

        for row in connection.execute(
            "SELECT id AS id, customer_id AS customer_id, employee_id AS employee_id, vehicle_id AS vehicle_id, license_plate AS license_plate, days AS days, daily_rate AS daily_rate, CASE status WHEN 'active' THEN 'active' WHEN 'returned' THEN 'returned' END AS status, rental_amount AS rental_amount, insurance_amount AS insurance_amount, gross_total AS gross_total, discount_rate AS discount_rate, discount_amount AS discount_amount, final_amount AS final_amount, rental_date AS rental_date, return_date AS return_date FROM rentals ORDER BY id"
        ):
            rental = dict(row)

            for field in monetary_fields:
                rental[field] = Decimal(rental[field])

            rentals[rental["id"]] = rental

    return vehicles, customers, employees, rentals
