"""Menu acadêmico (dados mantidos apenas em memória).

Execute: python3 locadora_veiculos.py
A versão com banco de dados é iniciada por main.py.
"""

from funcoes import (
    CENTAVOS, DESCONTO_INCLUI_SEGURO,
    formatar_moeda, ler_inteiro_positivo, ler_texto, ler_valor_aluguel,
    ler_placa, placa_ja_cadastrada, cadastrar_veiculo, cadastrar_pessoa,
    listar_veiculos_disponiveis, listar_pessoas, calcular_locacao,
    listar_modelos_disponiveis, emitir_comprovante, realizar_locacao,
    consultar_comprovante, gerar_relatorio,
)


def menu_principal():
    veiculos = {}
    clientes = {}
    colaboradores = {}
    locacoes = {}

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

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_veiculo(veiculos)
        elif opcao == "2":
            cadastrar_pessoa(clientes, "cliente")
        elif opcao == "3":
            cadastrar_pessoa(colaboradores, "colaborador")
        elif opcao == "4":
            listar_veiculos_disponiveis(veiculos)
        elif opcao == "5":
            listar_pessoas(clientes, "clientes")
        elif opcao == "6":
            listar_pessoas(colaboradores, "colaboradores")
        elif opcao == "7":
            realizar_locacao(veiculos, clientes, colaboradores, locacoes)
        elif opcao == "8":
            consultar_comprovante(locacoes, clientes, colaboradores, veiculos)
        elif opcao == "9":
            gerar_relatorio(veiculos, clientes, colaboradores, locacoes)
        elif opcao == "0":
            print("Sistema encerrado. Até logo!")
            break
        else:
            print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    menu_principal()
