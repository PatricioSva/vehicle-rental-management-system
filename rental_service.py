
"""Regras de negócio, validações, cadastros e locações da aplicação.

As operações recebem os dados por argumento. O armazenamento fica
separado em armazenamento.py.
"""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import datetime


CENTS = Decimal("0.01")
DISCOUNT_INCLUDES_INSURANCE = True  # Confirmar com o professor.


# ==================================================
# 1. FUNÇÕES AUXILIARES E VALIDAÇÕES
# ==================================================


def format_currency(value):
    """Format a monetary amount in Brazilian reais."""
    return f"BRL {value:,.2f}"



def read_positive_integer(message):
    """Solicita um número inteiro maior que zero."""
    while True:
        try:
            number = int(input(message))
        except ValueError:
            print("Error: enter an integer.")
            continue

        if number > 0:
            return number

        print("Error: the number must be greater than zero.")


def read_text(message):
    """Solicita um texto que não esteja vazio."""
    while True:
        text = input(message).strip()

        if text:
            return text

        print("Error: this field cannot be empty.")


def read_daily_rate():
    """Lê uma diária positiva, com até duas casas decimais."""
    while True:
        text = input("Daily rental rate (BRL): ").strip().replace(",", ".")

        try:
            value = Decimal(text)

            if not value.is_finite():
                raise InvalidOperation

            rounded_value = value.quantize(Decimal("0.01"))

        except InvalidOperation:
            print("Error: enter a valid amount, such as 120.50.")
            continue

        if value > 0 and value == rounded_value:
            return rounded_value

        print("Error: enter a positive amount with up to two decimal places.")


def read_license_plate(message):
    """Aceita placas brasileiras antigas e Mercosul."""
    while True:
        license_plate = input(message).upper().replace("-", "").replace(" ", "")

        if len(license_plate) == 7 and license_plate.isascii():
            three_letters = license_plate[:3].isalpha()

            old_format = license_plate[3:].isdigit()

            mercosur_format = (
                license_plate[3].isdigit()
                and license_plate[4].isalpha()
                and license_plate[5:].isdigit()
            )

            if three_letters and (old_format or mercosur_format):
                return license_plate

        print("Error: use the format ABC1234 or ABC1D23.")


def license_plate_exists(vehicles, license_plate):
    """Verifica se a placa já pertence a algum veículo."""
    for vehicle in vehicles.values():
        if license_plate in vehicle["license_plates"]:
            return True

    return False


# ==================================================
# 2. CADASTROS
# ==================================================

def register_vehicle(vehicles):
    print("\n--- VEHICLE REGISTRATION ---")

    record_id = read_positive_integer("Fleet model ID: ")

    if record_id in vehicles:
        print("Error: a vehicle model with this ID already exists.")
        return

    brand = read_text("Brand: ")
    model = read_text("Model: ")
    quantity = read_positive_integer("Number of vehicles: ")
    rental_amount = read_daily_rate()

    license_plates = []

    for number in range(1, quantity + 1):
        while True:
            license_plate = read_license_plate(
                f"Vehicle license plate {number}/{quantity}: "
            )

            if license_plate in license_plates or license_plate_exists(vehicles, license_plate):
                print("Error: this license plate is already registered.")
                continue

            license_plates.append(license_plate)
            break

    vehicles[record_id] = {
        "id": record_id,
        "brand": brand,
        "model": model,
        "quantity": quantity,
        "rental_amount": rental_amount,
        "license_plates": license_plates,
        "available_plates": license_plates.copy(),
    }

    print("Vehicle(s) registered successfully!")


def register_person(people, person_type):
    """Usada tanto para clientes quanto para colaboradores."""
    print(f"\n--- REGISTRATION: {person_type.upper()} ---")

    record_id = read_positive_integer("ID: ")

    if record_id in people:
        print(f"Error: a {person_type} with this ID already exists.")
        return

    name = read_text("Name: ")

    people[record_id] = {
        "id": record_id,
        "name": name
    }

    print(f"{person_type.capitalize()} registered successfully!")


# ==================================================
# 3. CONSULTAS
# ==================================================

def list_vehicle_fleet(vehicles):
    print("\n--- VEHICLE FLEET ---")

    if not vehicles:
        print("No registered vehicles.")
        return

    for vehicle in vehicles.values():
        available = len(vehicle["available_plates"])

        print(
            f"ID: {vehicle['id']} | "
            f"{vehicle['brand']} {vehicle['model']}"
        )

        print(
            f"  Total quantity: {vehicle['quantity']} | "
            f"Available: {available}"
        )

        print(
            f"  Daily rate: {format_currency(vehicle['rental_amount'])}"
        )

        print(
            "  Available license plates: "
            + (", ".join(vehicle["available_plates"]) or "none")
        )


def list_people(people, person_type):
    print(f"\n--- {person_type.upper()} ---")

    if not people:
        print("No records found.")
        return

    for person in people.values():
        print(
            f"ID: {person['id']} | "
            f"Name: {person['name']}"
        )


# ==================================================
# 4. CÁLCULOS FINANCEIROS
# ==================================================

def calculate_rental(
    daily_rate,
    days,
    discount_includes_insurance=DISCOUNT_INCLUDES_INSURANCE
):
    """Calcula aluguel, seguro, desconto e valor final."""

    rental_amount = (daily_rate * days).quantize(CENTS)

    insurance_amount = (rental_amount * Decimal("0.25")).quantize(
        CENTS,
        rounding=ROUND_HALF_UP
    )

    gross_total = rental_amount + insurance_amount

    if days > 30:
        discount_rate = Decimal("0.20")
    elif days > 15:
        discount_rate = Decimal("0.10")
    elif days > 5:
        discount_rate = Decimal("0.05")
    else:
        discount_rate = Decimal("0.00")

    discount_base = (
        gross_total if discount_includes_insurance else rental_amount
    )

    discount_amount = (discount_base * discount_rate).quantize(
        CENTS,
        rounding=ROUND_HALF_UP
    )

    final_amount = gross_total - discount_amount

    return {
        "rental_amount": rental_amount,
        "insurance_amount": insurance_amount,
        "gross_total": gross_total,
        "discount_rate": discount_rate,
        "discount_amount": discount_amount,
        "final_amount": final_amount,
    }


# ==================================================
# 5. LOCAÇÕES
# ==================================================

def list_available_models(vehicles):
    """Exibe somente os modelos com unidades livres."""
    print("\n--- AVAILABLE MODELS ---")

    found = False

    for vehicle in vehicles.values():
        available_quantity = len(vehicle["available_plates"])

        if available_quantity > 0:
            found = True

            print(
                f"{vehicle['id']} - "
                f"{vehicle['brand']} {vehicle['model']} | "
                f"Available units: {available_quantity} | "
                f"Daily rate: {format_currency(vehicle['rental_amount'])}"
            )

    if not found:
        print("No vehicles are currently available.")


def display_receipt(rental, customers, employees, vehicles):
    """Apresenta os dados da locação no terminal."""

    customer = customers[rental["customer_id"]]
    employee = employees[rental["employee_id"]]
    vehicle = vehicles[rental["vehicle_id"]]

    print("\n========== RENTAL RECEIPT ==========")

    print(f"Rental ID: {rental['id']}")

    print(
        f"Customer: {customer['name']} "
        f"(ID {customer['id']})"
    )

    print(
        f"Employee: {employee['name']} "
        f"(ID {employee['id']})"
    )

    print(f"Vehicle: {vehicle['brand']} {vehicle['model']}")
    print(f"License plate: {rental['license_plate']}")
    print(f"Rental days: {rental['days']}")

    print(
        f"Daily rental rate: "
        f"{format_currency(rental['daily_rate'])}"
    )

    print(
        f"Rental subtotal: "
        f"{format_currency(rental['rental_amount'])}"
    )

    print(
        f"Insurance (25%): "
        f"{format_currency(rental['insurance_amount'])}"
    )

    print(
        f"Total before discount: "
        f"{format_currency(rental['gross_total'])}"
    )

    print(
        f"Discount ({rental['discount_rate'] * 100:.0f}%): "
        f"{format_currency(rental['discount_amount'])}"
    )

    print(
        f"FINAL AMOUNT: "
        f"{format_currency(rental['final_amount'])}"
    )

    print("============================================")


def create_rental(vehicles, customers, employees, rentals):
    """Valida os dados, registra uma locação e ocupa uma placa."""

    print("\n--- CREATE RENTAL ---")

    if not customers:
        print("Register at least one customer before creating rentals.")
        return

    if not employees:
        print("Register at least one employee before creating rentals.")
        return

    if not any(
        v["available_plates"] for v in vehicles.values()
    ):
        print("No vehicles are currently available.")
        return

    customer_id = read_positive_integer("Customer ID: ")

    if customer_id not in customers:
        print("Error: customer not registered.")
        return

    employee_id = read_positive_integer(
        "Employee ID: "
    )

    if employee_id not in employees:
        print("Error: employee not registered.")
        return

    list_available_models(vehicles)

    vehicle_id = read_positive_integer(
        "Selected model ID: "
    )

    vehicle = vehicles.get(vehicle_id)

    if vehicle is None:
        print("Error: vehicle model not registered.")
        return

    if not vehicle["available_plates"]:
        print("Error: no available units of this model.")
        return

    days = read_positive_integer(
        "Number of rental days: "
    )

    amounts = calculate_rental(
        vehicle["rental_amount"],
        days
    )

    license_plate = vehicle["available_plates"].pop(0)

    rental_id = len(rentals) + 1

    rental = {
        "id": rental_id,
        "customer_id": customer_id,
        "employee_id": employee_id,
        "vehicle_id": vehicle_id,
        "license_plate": license_plate,
        "days": days,
        "daily_rate": vehicle["rental_amount"],
        "status": "active",
        **amounts,
    }

    rentals[rental_id] = rental

    print("\nRental created successfully!")

    display_receipt(
        rental,
        customers,
        employees,
        vehicles
    )


def view_receipt(
    rentals,
    customers,
    employees,
    vehicles
):
    print("\n--- VIEW RENTAL RECEIPT ---")

    if not rentals:
        print("No registered rentals.")
        return

    record_id = read_positive_integer("Rental ID: ")

    rental = rentals.get(record_id)

    if rental is None:
        print("Error: rental not found.")
        return

    display_receipt(
        rental,
        customers,
        employees,
        vehicles
    )


# ==================================================
# 6. RELATÓRIOS
# ==================================================

def generate_report(vehicles, customers, employees, rentals):
    """Mostra a frota, os clientes e os totais financeiros."""

    print("\n============== MANAGEMENT REPORT ==============")

    print("\n--- AVAILABLE VEHICLES ---")

    available_count = 0

    for vehicle in vehicles.values():
        for license_plate in vehicle["available_plates"]:
            available_count += 1

            print(
                f"{license_plate} | "
                f"{vehicle['brand']} {vehicle['model']} | "
                f"ID: {vehicle['id']}"
            )

    if available_count == 0:
        print("No available vehicles.")

    print("\n--- RENTED VEHICLES ---")

    rented_count = 0

    for rental in rentals.values():
        if rental["status"] == "active":
            rented_count += 1

            vehicle = vehicles[rental["vehicle_id"]]
            customer = customers[rental["customer_id"]]
            employee = employees[rental["employee_id"]]

            print(
                f"{rental['license_plate']} | "
                f"{vehicle['brand']} {vehicle['model']} | "
                f"Customer: {customer['name']} | "
                f"Employee: {employee['name']} | "
                f"Rental ID {rental['id']}"
            )

    if rented_count == 0:
        print("No rented vehicles.")

    print("\n--- ALL REGISTERED CUSTOMERS ---")

    if not customers:
        print("No registered customers.")
    else:
        for customer in customers.values():
            print(
                f"ID: {customer['id']} | "
                f"Name: {customer['name']}"
            )

    total_rental_charges = Decimal("0.00")
    total_insurance = Decimal("0.00")
    total_rentals = Decimal("0.00")
    total_discounts = Decimal("0.00")
    total_final_amount = Decimal("0.00")

    for rental in rentals.values():
        total_rental_charges += rental["rental_amount"]
        total_insurance += rental["insurance_amount"]
        total_rentals += rental["gross_total"]
        total_discounts += rental["discount_amount"]
        total_final_amount += rental["final_amount"]

    print("\n--- FINANCIAL SUMMARY ---")

    print(f"Total rentals: {len(rentals)}")
    print(f"Available vehicles: {available_count}")
    print(f"Rented vehicles: {rented_count}")

    print(
        f"Total rental charges: "
        f"{format_currency(total_rental_charges)}"
    )

    print(
        f"Total insurance charges: "
        f"{format_currency(total_insurance)}"
    )

    print(
        "Total rental value before discounts: "
        f"{format_currency(total_rentals)}"
    )

    print(
        f"Total discounts: "
        f"{format_currency(total_discounts)}"
    )

    print(
        f"FINAL RENTAL VALUE: "
        f"{format_currency(total_final_amount)}"
    )

    print("=============================================")


# ==================================================
# 7. DATAS E DEVOLUÇÕES
# ==================================================

def current_datetime():
    """Retorna a data local no formato gravado no banco."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def return_vehicle(vehicles, rentals):
    """Encerra uma locação e libera sua placa."""

    print("\n--- VEHICLE RETURN ---")

    if not rentals:
        print("No registered rentals.")
        return False

    record_id = read_positive_integer("Rental ID: ")

    rental = rentals.get(record_id)

    if rental is None:
        print("Error: rental not found.")
        return False

    if rental["status"] != "active":
        print("Error: this vehicle has already been returned.")
        return False

    vehicle = vehicles[rental["vehicle_id"]]
    license_plate = rental["license_plate"]

    if license_plate not in vehicle["available_plates"]:
        vehicle["available_plates"].append(license_plate)

    rental["status"] = "returned"
    rental["return_date"] = current_datetime()

    print(
        f"Return completed: license plate {license_plate} "
        f"is available again."
    )

    return True
