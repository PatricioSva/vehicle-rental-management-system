
"""Exportação de contratos para arquivo CSV.

Os dados detalhados contêm nomes e placas: mantenha privados.
"""

import csv
from pathlib import Path


def exportar_csv(locacoes, clientes, colaboradores, veiculos, pasta):
    """Cria dados tabulares adequados a planilhas e análises."""

    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)

    destino = pasta / "locacoes.csv"

    colunas = [
        "codigo",
        "data_locacao",
        "data_devolucao",
        "cliente",
        "colaborador",
        "marca",
        "modelo",
        "placa",
        "dias",
        "diaria",
        "aluguel",
        "seguro",
        "total_bruto",
        "desconto_percentual",
        "desconto_valor",
        "total_final",
        "situacao"
    ]

    with destino.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=colunas,
            delimiter=";"
        )

        escritor.writeheader()

        for locacao in locacoes.values():

            veiculo = veiculos[locacao["codigo_veiculo"]]

            escritor.writerow({
                "codigo": locacao["codigo"],

                "data_locacao": locacao.get("data_locacao") or "",

                "data_devolucao": locacao.get("data_devolucao") or "",

                "cliente": clientes[
                    locacao["codigo_cliente"]
                ]["nome"],

                "colaborador": colaboradores[
                    locacao["codigo_colaborador"]
                ]["nome"],

                "marca": veiculo["marca"],

                "modelo": veiculo["modelo"],

                "placa": locacao["placa"],

                "dias": locacao["dias"],

                "diaria": str(locacao["valor_unitario"]),

                "aluguel": str(locacao["valor_aluguel"]),

                "seguro": str(locacao["valor_seguro"]),

                "total_bruto": str(locacao["valor_total"]),

                "desconto_percentual": str(
                    locacao["taxa_desconto"] * 100
                ),

                "desconto_valor": str(
                    locacao["valor_desconto"]
                ),

                "total_final": str(locacao["valor_final"]),

                "situacao": locacao["situacao"]
            })

    return destino
