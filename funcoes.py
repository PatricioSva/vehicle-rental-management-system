
"""Regras de negócio, validações, cadastros e locações da aplicação.

As operações recebem os dados por argumento. O armazenamento fica
separado em armazenamento.py.
"""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import datetime


CENTAVOS = Decimal("0.01")
DESCONTO_INCLUI_SEGURO = True  # Confirmar com o professor.


# ==================================================
# 1. FUNÇÕES AUXILIARES E VALIDAÇÕES
# ==================================================

def formatar_moeda(valor):
    """Converte um Decimal para o formato brasileiro."""
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def ler_inteiro_positivo(mensagem):
    """Solicita um número inteiro maior que zero."""
    while True:
        try:
            numero = int(input(mensagem))
        except ValueError:
            print("Erro: digite um número inteiro.")
            continue

        if numero > 0:
            return numero

        print("Erro: o número precisa ser maior que zero.")


def ler_texto(mensagem):
    """Solicita um texto que não esteja vazio."""
    while True:
        texto = input(mensagem).strip()

        if texto:
            return texto

        print("Erro: este campo não pode ficar vazio.")


def ler_valor_aluguel():
    """Lê uma diária positiva, com até duas casas decimais."""
    while True:
        texto = input("Valor da diária (R$): ").strip().replace(",", ".")

        try:
            valor = Decimal(texto)

            if not valor.is_finite():
                raise InvalidOperation

            valor_centavos = valor.quantize(Decimal("0.01"))

        except InvalidOperation:
            print("Erro: informe um valor válido, como 120,50.")
            continue

        if valor > 0 and valor == valor_centavos:
            return valor_centavos

        print("Erro: informe um valor positivo com até duas casas decimais.")


def ler_placa(mensagem):
    """Aceita placas brasileiras antigas e Mercosul."""
    while True:
        placa = input(mensagem).upper().replace("-", "").replace(" ", "")

        if len(placa) == 7 and placa.isascii():
            tres_letras = placa[:3].isalpha()

            formato_antigo = placa[3:].isdigit()

            formato_mercosul = (
                placa[3].isdigit()
                and placa[4].isalpha()
                and placa[5:].isdigit()
            )

            if tres_letras and (formato_antigo or formato_mercosul):
                return placa

        print("Erro: use o formato ABC1234 ou ABC1D23.")


def placa_ja_cadastrada(veiculos, placa):
    """Verifica se a placa já pertence a algum veículo."""
    for veiculo in veiculos.values():
        if placa in veiculo["placas"]:
            return True

    return False


# ==================================================
# 2. CADASTROS
# ==================================================

def cadastrar_veiculo(veiculos):
    print("\n--- CADASTRO DE VEÍCULO ---")

    codigo = ler_inteiro_positivo("Código do modelo/frota: ")

    if codigo in veiculos:
        print("Erro: já existe um veículo cadastrado com esse código.")
        return

    marca = ler_texto("Marca: ")
    modelo = ler_texto("Modelo: ")
    quantidade = ler_inteiro_positivo("Quantidade de veículos: ")
    valor_aluguel = ler_valor_aluguel()

    placas = []

    for numero in range(1, quantidade + 1):
        while True:
            placa = ler_placa(
                f"Placa do veículo {numero}/{quantidade}: "
            )

            if placa in placas or placa_ja_cadastrada(veiculos, placa):
                print("Erro: essa placa já foi cadastrada.")
                continue

            placas.append(placa)
            break

    veiculos[codigo] = {
        "codigo": codigo,
        "marca": marca,
        "modelo": modelo,
        "quantidade": quantidade,
        "valor_aluguel": valor_aluguel,
        "placas": placas,
        "placas_disponiveis": placas.copy(),
    }

    print("Veículo(s) cadastrado(s) com sucesso!")


def cadastrar_pessoa(pessoas, tipo):
    """Usada tanto para clientes quanto para colaboradores."""
    print(f"\n--- CADASTRO DE {tipo.upper()} ---")

    codigo = ler_inteiro_positivo("Código: ")

    if codigo in pessoas:
        print(f"Erro: já existe um {tipo} com esse código.")
        return

    nome = ler_texto("Nome: ")

    pessoas[codigo] = {
        "codigo": codigo,
        "nome": nome
    }

    print(f"{tipo.capitalize()} cadastrado com sucesso!")


# ==================================================
# 3. CONSULTAS
# ==================================================

def listar_veiculos_disponiveis(veiculos):
    print("\n--- FROTA DE VEÍCULOS ---")

    if not veiculos:
        print("Nenhum veículo cadastrado.")
        return

    for veiculo in veiculos.values():
        disponiveis = len(veiculo["placas_disponiveis"])

        print(
            f"Código: {veiculo['codigo']} | "
            f"{veiculo['marca']} {veiculo['modelo']}"
        )

        print(
            f"  Quantidade total: {veiculo['quantidade']} | "
            f"Disponíveis: {disponiveis}"
        )

        print(
            f"  Diária: {formatar_moeda(veiculo['valor_aluguel'])}"
        )

        print(
            "  Placas disponíveis: "
            + (", ".join(veiculo["placas_disponiveis"]) or "nenhuma")
        )


def listar_pessoas(pessoas, tipo):
    print(f"\n--- {tipo.upper()} ---")

    if not pessoas:
        print("Nenhum cadastro encontrado.")
        return

    for pessoa in pessoas.values():
        print(
            f"Código: {pessoa['codigo']} | "
            f"Nome: {pessoa['nome']}"
        )


# ==================================================
# 4. CÁLCULOS FINANCEIROS
# ==================================================

def calcular_locacao(
    valor_diaria,
    dias,
    desconto_inclui_seguro=DESCONTO_INCLUI_SEGURO
):
    """Calcula aluguel, seguro, desconto e valor final."""

    valor_aluguel = (valor_diaria * dias).quantize(CENTAVOS)

    valor_seguro = (valor_aluguel * Decimal("0.25")).quantize(
        CENTAVOS,
        rounding=ROUND_HALF_UP
    )

    valor_total = valor_aluguel + valor_seguro

    if dias > 30:
        taxa_desconto = Decimal("0.20")
    elif dias > 15:
        taxa_desconto = Decimal("0.10")
    elif dias > 5:
        taxa_desconto = Decimal("0.05")
    else:
        taxa_desconto = Decimal("0.00")

    base_desconto = (
        valor_total if desconto_inclui_seguro else valor_aluguel
    )

    valor_desconto = (base_desconto * taxa_desconto).quantize(
        CENTAVOS,
        rounding=ROUND_HALF_UP
    )

    valor_final = valor_total - valor_desconto

    return {
        "valor_aluguel": valor_aluguel,
        "valor_seguro": valor_seguro,
        "valor_total": valor_total,
        "taxa_desconto": taxa_desconto,
        "valor_desconto": valor_desconto,
        "valor_final": valor_final,
    }


# ==================================================
# 5. LOCAÇÕES
# ==================================================

def listar_modelos_disponiveis(veiculos):
    """Exibe somente os modelos com unidades livres."""
    print("\n--- MODELOS DISPONÍVEIS ---")

    encontrou = False

    for veiculo in veiculos.values():
        quantidade_livre = len(veiculo["placas_disponiveis"])

        if quantidade_livre > 0:
            encontrou = True

            print(
                f"{veiculo['codigo']} - "
                f"{veiculo['marca']} {veiculo['modelo']} | "
                f"Livres: {quantidade_livre} | "
                f"Diária: {formatar_moeda(veiculo['valor_aluguel'])}"
            )

    if not encontrou:
        print("Não existem veículos disponíveis no momento.")


def emitir_comprovante(locacao, clientes, colaboradores, veiculos):
    """Apresenta os dados da locação no terminal."""

    cliente = clientes[locacao["codigo_cliente"]]
    colaborador = colaboradores[locacao["codigo_colaborador"]]
    veiculo = veiculos[locacao["codigo_veiculo"]]

    print("\n========== COMPROVANTE DE LOCAÇÃO ==========")

    print(f"Locação nº: {locacao['codigo']}")

    print(
        f"Cliente: {cliente['nome']} "
        f"(código {cliente['codigo']})"
    )

    print(
        f"Colaborador: {colaborador['nome']} "
        f"(código {colaborador['codigo']})"
    )

    print(f"Veículo: {veiculo['marca']} {veiculo['modelo']}")
    print(f"Placa: {locacao['placa']}")
    print(f"Quantidade de dias: {locacao['dias']}")

    print(
        f"Valor unitário (diária): "
        f"{formatar_moeda(locacao['valor_unitario'])}"
    )

    print(
        f"Valor total do aluguel: "
        f"{formatar_moeda(locacao['valor_aluguel'])}"
    )

    print(
        f"Seguro (25%): "
        f"{formatar_moeda(locacao['valor_seguro'])}"
    )

    print(
        f"Valor total da locação: "
        f"{formatar_moeda(locacao['valor_total'])}"
    )

    print(
        f"Desconto ({locacao['taxa_desconto'] * 100:.0f}%): "
        f"{formatar_moeda(locacao['valor_desconto'])}"
    )

    print(
        f"VALOR FINAL: "
        f"{formatar_moeda(locacao['valor_final'])}"
    )

    print("============================================")


def realizar_locacao(veiculos, clientes, colaboradores, locacoes):
    """Valida os dados, registra uma locação e ocupa uma placa."""

    print("\n--- REALIZAR LOCAÇÃO ---")

    if not clientes:
        print("Cadastre pelo menos um cliente antes de realizar locações.")
        return

    if not colaboradores:
        print("Cadastre pelo menos um colaborador antes de realizar locações.")
        return

    if not any(
        v["placas_disponiveis"] for v in veiculos.values()
    ):
        print("Não existem veículos disponíveis no momento.")
        return

    codigo_cliente = ler_inteiro_positivo("Código do cliente: ")

    if codigo_cliente not in clientes:
        print("Erro: cliente não cadastrado.")
        return

    codigo_colaborador = ler_inteiro_positivo(
        "Código do colaborador: "
    )

    if codigo_colaborador not in colaboradores:
        print("Erro: colaborador não cadastrado.")
        return

    listar_modelos_disponiveis(veiculos)

    codigo_veiculo = ler_inteiro_positivo(
        "Código do modelo desejado: "
    )

    veiculo = veiculos.get(codigo_veiculo)

    if veiculo is None:
        print("Erro: modelo não cadastrado.")
        return

    if not veiculo["placas_disponiveis"]:
        print("Erro: não há unidades disponíveis desse modelo.")
        return

    dias = ler_inteiro_positivo(
        "Quantidade de dias da locação: "
    )

    valores = calcular_locacao(
        veiculo["valor_aluguel"],
        dias
    )

    placa = veiculo["placas_disponiveis"].pop(0)

    codigo_locacao = len(locacoes) + 1

    locacao = {
        "codigo": codigo_locacao,
        "codigo_cliente": codigo_cliente,
        "codigo_colaborador": codigo_colaborador,
        "codigo_veiculo": codigo_veiculo,
        "placa": placa,
        "dias": dias,
        "valor_unitario": veiculo["valor_aluguel"],
        "situacao": "ativa",
        **valores,
    }

    locacoes[codigo_locacao] = locacao

    print("\nLocação realizada com sucesso!")

    emitir_comprovante(
        locacao,
        clientes,
        colaboradores,
        veiculos
    )


def consultar_comprovante(
    locacoes,
    clientes,
    colaboradores,
    veiculos
):
    print("\n--- CONSULTAR COMPROVANTE ---")

    if not locacoes:
        print("Nenhuma locação registrada.")
        return

    codigo = ler_inteiro_positivo("Número da locação: ")

    locacao = locacoes.get(codigo)

    if locacao is None:
        print("Erro: locação não encontrada.")
        return

    emitir_comprovante(
        locacao,
        clientes,
        colaboradores,
        veiculos
    )


# ==================================================
# 6. RELATÓRIOS
# ==================================================

def gerar_relatorio(veiculos, clientes, colaboradores, locacoes):
    """Mostra a frota, os clientes e os totais financeiros."""

    print("\n============== RELATÓRIO GERAL ==============")

    print("\n--- VEÍCULOS DISPONÍVEIS ---")

    quantidade_disponiveis = 0

    for veiculo in veiculos.values():
        for placa in veiculo["placas_disponiveis"]:
            quantidade_disponiveis += 1

            print(
                f"{placa} | "
                f"{veiculo['marca']} {veiculo['modelo']} | "
                f"Código: {veiculo['codigo']}"
            )

    if quantidade_disponiveis == 0:
        print("Nenhum veículo disponível.")

    print("\n--- VEÍCULOS LOCADOS ---")

    quantidade_locados = 0

    for locacao in locacoes.values():
        if locacao["situacao"] == "ativa":
            quantidade_locados += 1

            veiculo = veiculos[locacao["codigo_veiculo"]]
            cliente = clientes[locacao["codigo_cliente"]]
            colaborador = colaboradores[locacao["codigo_colaborador"]]

            print(
                f"{locacao['placa']} | "
                f"{veiculo['marca']} {veiculo['modelo']} | "
                f"Cliente: {cliente['nome']} | "
                f"Colaborador: {colaborador['nome']} | "
                f"Locação nº {locacao['codigo']}"
            )

    if quantidade_locados == 0:
        print("Nenhum veículo locado.")

    print("\n--- TODOS OS CLIENTES CADASTRADOS ---")

    if not clientes:
        print("Nenhum cliente cadastrado.")
    else:
        for cliente in clientes.values():
            print(
                f"Código: {cliente['codigo']} | "
                f"Nome: {cliente['nome']}"
            )

    total_alugueis = Decimal("0.00")
    total_seguros = Decimal("0.00")
    total_locacoes = Decimal("0.00")
    total_descontos = Decimal("0.00")
    total_finais = Decimal("0.00")

    for locacao in locacoes.values():
        total_alugueis += locacao["valor_aluguel"]
        total_seguros += locacao["valor_seguro"]
        total_locacoes += locacao["valor_total"]
        total_descontos += locacao["valor_desconto"]
        total_finais += locacao["valor_final"]

    print("\n--- RESUMO FINANCEIRO ---")

    print(f"Total de locações realizadas: {len(locacoes)}")
    print(f"Veículos disponíveis: {quantidade_disponiveis}")
    print(f"Veículos locados: {quantidade_locados}")

    print(
        f"Total dos aluguéis: "
        f"{formatar_moeda(total_alugueis)}"
    )

    print(
        f"Total dos seguros: "
        f"{formatar_moeda(total_seguros)}"
    )

    print(
        "Valor total das locações (antes dos descontos): "
        f"{formatar_moeda(total_locacoes)}"
    )

    print(
        f"Total de descontos concedidos: "
        f"{formatar_moeda(total_descontos)}"
    )

    print(
        f"VALOR FINAL DAS LOCAÇÕES: "
        f"{formatar_moeda(total_finais)}"
    )

    print("=============================================")


# ==================================================
# 7. DATAS E DEVOLUÇÕES
# ==================================================

def data_atual():
    """Retorna a data local no formato gravado no banco."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def devolver_veiculo(veiculos, locacoes):
    """Encerra uma locação e libera sua placa."""

    print("\n--- DEVOLUÇÃO DE VEÍCULO ---")

    if not locacoes:
        print("Nenhuma locação registrada.")
        return False

    codigo = ler_inteiro_positivo("Número da locação: ")

    locacao = locacoes.get(codigo)

    if locacao is None:
        print("Erro: locação não encontrada.")
        return False

    if locacao["situacao"] != "ativa":
        print("Erro: este veículo já foi devolvido.")
        return False

    veiculo = veiculos[locacao["codigo_veiculo"]]
    placa = locacao["placa"]

    if placa not in veiculo["placas_disponiveis"]:
        veiculo["placas_disponiveis"].append(placa)

    locacao["situacao"] = "devolvida"
    locacao["data_devolucao"] = data_atual()

    print(
        f"Devolução concluída: placa {placa} "
        f"novamente disponível."
    )

    return True
