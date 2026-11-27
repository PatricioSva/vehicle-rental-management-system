"""Menu acadêmico (dados mantidos apenas em memória).

Execute: python3 locadora_veiculos.py
A versão com banco de dados é iniciada por main.py.
"""

from rental_service import (
    CENTS, DISCOUNT_INCLUDES_INSURANCE,
    format_currency, read_positive_integer, read_text, read_daily_rate,
    read_license_plate, license_plate_exists, register_vehicle, register_person,
    list_vehicle_fleet, list_people, calculate_rental,
    list_available_models, display_receipt, create_rental,
    view_receipt, generate_report,
)


def main_menu():
    vehicles = {}
    customers = {}
    employees = {}
    rentals = {}

    while True:
        print("\n========== LOCADORA DE VEÍCULOS ==========")
        print("1 - Cadastrar veículo")
        print("2 - Cadastrar cliente")
        print("3 - Cadastrar colaborador")
        print("4 - Consultar frota")
        print("5 - Listar clientes")
        print("6 - Listar colaboradores")
        print("7 - Realizar locação")
        print("8 - Consultar comprovante")
        print("9 - Emitir relatório geral")
        print("0 - Sair")

        option = input("Escolha uma opção: ").strip()

        if option == "1":
            register_vehicle(vehicles)
        elif option == "2":
            register_person(customers, "cliente")
        elif option == "3":
            register_person(employees, "colaborador")
        elif option == "4":
            list_vehicle_fleet(vehicles)
        elif option == "5":
            list_people(customers, "clientes")
        elif option == "6":
            list_people(employees, "colaboradores")
        elif option == "7":
            create_rental(vehicles, customers, employees, rentals)
        elif option == "8":
            view_receipt(rentals, customers, employees, vehicles)
        elif option == "9":
            generate_report(vehicles, customers, employees, rentals)
        elif option == "0":
            print("Sistema encerrado. Até logo!")
            break
        else:
            print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main_menu()
