
"""Menu da edição de portfólio: coordena as funcionalidades.

As regras ficam em funcoes.py. Persistência, PDF, CSV, dados e ML
ficam nos seus respectivos módulos. O ponto de entrada é main.py.
"""

from pathlib import Path

import armazenamento
import funcoes as core
from funcoes import data_atual, devolver_veiculo
from exportacao_csv import exportar_csv
from comprovante_pdf import gerar_pdf

PASTA_PROJETO = Path(__file__).resolve().parent
BANCO = PASTA_PROJETO / "locadora.db"
PASTA_COMPROVANTES = PASTA_PROJETO / "comprovantes"
PASTA_RELATORIOS = PASTA_PROJETO / "relatorios"


def executar():
    armazenamento.inicializar_banco(BANCO)

    veiculos, clientes, colaboradores, locacoes = (
        armazenamento.carregar_estado(BANCO)
    )

    print(f"Dados recuperados: {len(locacoes)} locação(ões) anterior(es).")

    def salvar():
        armazenamento.salvar_estado(
            BANCO, veiculos, clientes, colaboradores, locacoes
        )

    while True:
        print("\n========== LOCADORA | EDIÇÃO PORTFÓLIO ==========")
        print("1 - Cadastrar veículo")
        print("2 - Cadastrar cliente")
        print("3 - Cadastrar colaborador")
        print("4 - Consultar frota")
        print("5 - Listar clientes")
        print("6 - Listar colaboradores")
        print("7 - Realizar locação")
        print("8 - Consultar comprovante")
        print("9 - Relatório geral")
        print("10 - Devolver veículo")
        print("11 - Salvar comprovante em PDF")
        print("12 - Exportar locações em CSV")
        print("13 - Analisar locações com Pandas")
        print("14 - Experimento de Machine Learning")
        print("15 - Instruções para abrir dashboard web")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            core.cadastrar_veiculo(veiculos)
            salvar()

        elif opcao == "2":
            core.cadastrar_pessoa(clientes, "cliente")
            salvar()

        elif opcao == "3":
            core.cadastrar_pessoa(colaboradores, "colaborador")
            salvar()

        elif opcao == "4":
            core.listar_veiculos_disponiveis(veiculos)

        elif opcao == "5":
            core.listar_pessoas(clientes, "clientes")

        elif opcao == "6":
            core.listar_pessoas(colaboradores, "colaboradores")

        elif opcao == "7":
            quantidade_anterior = len(locacoes)

            core.realizar_locacao(
                veiculos, clientes, colaboradores, locacoes
            )

            if len(locacoes) > quantidade_anterior:
                locacoes[max(locacoes)]["data_locacao"] = data_atual()

            salvar()

        elif opcao == "8":
            core.consultar_comprovante(
                locacoes, clientes, colaboradores, veiculos
            )

        elif opcao == "9":
            core.gerar_relatorio(
                veiculos, clientes, colaboradores, locacoes
            )

        elif opcao == "10":
            devolver_veiculo(veiculos, locacoes)
            salvar()

        elif opcao == "11":
            if not locacoes:
                print("Nenhuma locação registrada.")
                continue

            codigo = core.ler_inteiro_positivo("Número da locação: ")

            if codigo not in locacoes:
                print("Erro: locação não encontrada.")
                continue

            try:
                caminho = gerar_pdf(
                    locacoes[codigo],
                    clientes,
                    colaboradores,
                    veiculos,
                    PASTA_COMPROVANTES
                )
                print(f"PDF salvo em: {caminho}")

            except ImportError:
                print("Instale as dependências: pip install -r requirements.txt")

        elif opcao == "12":
            caminho = exportar_csv(
                locacoes,
                clientes,
                colaboradores,
                veiculos,
                PASTA_RELATORIOS
            )
            print(f"CSV salvo em: {caminho}")

        elif opcao == "13":
            try:
                from analise_dados import analisar_csv

                caminho = exportar_csv(
                    locacoes,
                    clientes,
                    colaboradores,
                    veiculos,
                    PASTA_RELATORIOS
                )

                analisar_csv(caminho, PASTA_RELATORIOS)

            except ImportError:
                print("Instale as dependências: pip install -r requirements.txt")

            except ValueError as erro:
                print(f"Erro ao analisar dados: {erro}")

        elif opcao == "14":
            try:
                from ml_demanda import (
                    carregar_historico,
                    demonstracao_sintetica,
                    prever_demanda,
                    exportar_experimento
                )

                print(
                    "1 - Dados reais (mínimo 24 meses) | "
                    "2 - Dados sintéticos de demonstração"
                )

                origem = input("Escolha 1 ou 2: ").strip()

                if origem == "2":
                    dados = demonstracao_sintetica()
                    fonte = "sintética"

                elif origem == "1":
                    csv_locacoes = exportar_csv(
                        locacoes,
                        clientes,
                        colaboradores,
                        veiculos,
                        PASTA_RELATORIOS
                    )

                    from analise_dados import analisar_csv

                    analisar_csv(csv_locacoes, PASTA_RELATORIOS)

                    dados = carregar_historico(
                        PASTA_RELATORIOS / "indicadores_modelo_mes.csv"
                    )

                    fonte = "real"

                else:
                    print("Opção inválida.")
                    continue

                grupos = sorted(set(zip(dados["marca"], dados["modelo"])))

                if not grupos:
                    print("Sem histórico para treinamento.")
                    continue

                for numero, (marca, modelo) in enumerate(grupos, start=1):
                    print(f"{numero} - {marca} {modelo}")

                escolha = core.ler_inteiro_positivo("Modelo (número): ")

                if escolha > len(grupos):
                    print("Modelo inexistente.")
                    continue

                resultado = prever_demanda(
                    dados,
                    *grupos[escolha - 1],
                    fonte=fonte
                )

                print(
                    f"Fonte: {resultado.fonte.upper()} "
                    "(dados artificiais se sintética)"
                )

                print(
                    f"MAE modelo: {resultado.mae_modelo:.2f} | "
                    f"MAE referência: {resultado.mae_baseline:.2f}"
                )

                print(
                    f"Estimativa para {resultado.mes_previsto}: "
                    f"{resultado.previsao_proximo_mes:.1f} locações"
                )

                print(
                    "Esta previsão é EXPERIMENTAL, "
                    "não um resultado operacional."
                )

                print(
                    f"Avaliação salva em: "
                    f"{exportar_experimento(resultado, PASTA_RELATORIOS)}"
                )

            except (ValueError, ImportError) as erro:
                print(f"Experimento indisponível: {erro}")

        elif opcao == "15":
            print("Para abrir o painel em outro terminal:")
            print("  python3 -m streamlit run dashboard.py")
            print("É preciso instalar as dependências de requirements.txt.")

        elif opcao == "0":
            salvar()
            print("Dados salvos. Até logo!")
            break

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    executar()
