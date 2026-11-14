
"""Testes automatizados do Projeto Integrador — Locadora."""

import csv
import tempfile
import unittest

from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import armazenamento
import funcoes
from exportacao_csv import exportar_csv


class TestesLocadora(unittest.TestCase):

    def setUp(self):
        """Prepara registros fictícios para cada teste."""

        self.veiculos = {
            101: {
                "codigo": 101,
                "marca": "Fiat",
                "modelo": "Argo",
                "quantidade": 2,
                "valor_aluguel": Decimal("100.00"),
                "placas": ["ABC1D23", "DEF4G56"],
                "placas_disponiveis": ["ABC1D23", "DEF4G56"]
            }
        }

        self.clientes = {
            1: {"codigo": 1, "nome": "Cliente Teste"}
        }

        self.colaboradores = {
            1: {"codigo": 1, "nome": "Colaborador Teste"}
        }

        self.locacoes = {}

    def criar_locacao(self, dias=16):
        """Simula uma locação usando os cadastros fictícios."""

        entradas = ["1", "1", "101", str(dias)]

        with patch("builtins.input", side_effect=entradas):
            funcoes.realizar_locacao(
                self.veiculos,
                self.clientes,
                self.colaboradores,
                self.locacoes
            )

    # =============================================
    # 1. TESTES DOS CÁLCULOS
    # =============================================

    def test_calculo_aluguel(self):
        resultado = funcoes.calcular_locacao(
            Decimal("100.00"), 16
        )

        self.assertEqual(
            resultado["valor_aluguel"],
            Decimal("1600.00")
        )

    def test_calculo_seguro(self):
        resultado = funcoes.calcular_locacao(
            Decimal("100.00"), 16
        )

        self.assertEqual(
            resultado["valor_seguro"],
            Decimal("400.00")
        )

    def test_descontos_por_duracao(self):

        casos = [
            (5, "0.00"),
            (6, "0.05"),
            (15, "0.05"),
            (16, "0.10"),
            (30, "0.10"),
            (31, "0.20")
        ]

        for dias, taxa in casos:
            with self.subTest(dias=dias):
                resultado = funcoes.calcular_locacao(
                    Decimal("100.00"), dias
                )

                self.assertEqual(
                    resultado["taxa_desconto"],
                    Decimal(taxa)
                )

    def test_valor_final(self):
        resultado = funcoes.calcular_locacao(
            Decimal("100.00"), 16
        )

        self.assertEqual(
            resultado["valor_final"],
            Decimal("1800.00")
        )

    def test_desconto_sem_incluir_seguro(self):
        resultado = funcoes.calcular_locacao(
            Decimal("100.00"),
            16,
            desconto_inclui_seguro=False
        )

        self.assertEqual(
            resultado["valor_final"],
            Decimal("1840.00")
        )

    # =============================================
    # 2. TESTES DOS CADASTROS
    # =============================================

    def test_cliente_cadastrado(self):
        self.assertIn(1, self.clientes)

        self.assertEqual(
            self.clientes[1]["nome"],
            "Cliente Teste"
        )

    def test_placa_duplicada(self):
        self.assertTrue(
            funcoes.placa_ja_cadastrada(
                self.veiculos, "ABC1D23"
            )
        )

        self.assertFalse(
            funcoes.placa_ja_cadastrada(
                self.veiculos, "XYZ9A99"
            )
        )

    def test_validacao_placa(self):
        with patch(
            "builtins.input",
            side_effect=["1234567", "ABC1D23"]
        ):
            placa = funcoes.ler_placa("Placa: ")

        self.assertEqual(placa, "ABC1D23")

    # =============================================
    # 3. TESTES DAS LOCAÇÕES
    # =============================================

    def test_realizar_locacao(self):
        self.criar_locacao()

        self.assertEqual(len(self.locacoes), 1)

        self.assertEqual(
            self.locacoes[1]["situacao"],
            "ativa"
        )

    def test_reducao_disponibilidade(self):
        self.criar_locacao()

        self.assertEqual(
            len(self.veiculos[101]["placas_disponiveis"]),
            1
        )

    def test_devolucao(self):
        self.criar_locacao()

        with patch("builtins.input", return_value="1"):
            resultado = funcoes.devolver_veiculo(
                self.veiculos, self.locacoes
            )

        self.assertTrue(resultado)

        self.assertEqual(
            self.locacoes[1]["situacao"],
            "devolvida"
        )

        self.assertEqual(
            len(self.veiculos[101]["placas_disponiveis"]),
            2
        )

    def test_impedir_devolucao_duplicada(self):
        self.criar_locacao()

        with patch("builtins.input", return_value="1"):
            funcoes.devolver_veiculo(
                self.veiculos, self.locacoes
            )

            segunda = funcoes.devolver_veiculo(
                self.veiculos, self.locacoes
            )

        self.assertFalse(segunda)

        self.assertEqual(
            len(self.veiculos[101]["placas_disponiveis"]),
            2
        )

    # =============================================
    # 4. TESTE DO SQLITE
    # =============================================

    def test_persistencia_sqlite(self):
        self.criar_locacao()

        with tempfile.TemporaryDirectory() as pasta:
            banco = Path(pasta) / "teste_locadora.db"

            armazenamento.inicializar_banco(banco)

            armazenamento.salvar_estado(
                banco,
                self.veiculos,
                self.clientes,
                self.colaboradores,
                self.locacoes
            )

            veiculos, clientes, colaboradores, locacoes = (
                armazenamento.carregar_estado(banco)
            )

            self.assertEqual(len(locacoes), 1)

            self.assertEqual(
                clientes[1]["nome"],
                "Cliente Teste"
            )

            self.assertEqual(
                len(veiculos[101]["placas_disponiveis"]),
                1
            )

    # =============================================
    # 5. TESTE DO CSV
    # =============================================

    def test_exportacao_csv(self):
        self.criar_locacao()

        with tempfile.TemporaryDirectory() as pasta:
            destino = exportar_csv(
                self.locacoes,
                self.clientes,
                self.colaboradores,
                self.veiculos,
                Path(pasta)
            )

            self.assertTrue(destino.exists())

            with destino.open(
                encoding="utf-8-sig",
                newline=""
            ) as arquivo:

                linhas = list(
                    csv.DictReader(arquivo, delimiter=";")
                )

            self.assertEqual(len(linhas), 1)

            self.assertEqual(
                linhas[0]["total_final"],
                "1800.00"
            )


if __name__ == "__main__":
    unittest.main()
