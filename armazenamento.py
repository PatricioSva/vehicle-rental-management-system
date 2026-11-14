
"""Persistência relacional da locadora em SQLite (biblioteca padrão)."""

from contextlib import closing
from decimal import Decimal
from pathlib import Path
import sqlite3


# ==================================================
# 1. CONEXÃO COM O BANCO DE DADOS
# ==================================================

def conectar(caminho):
    conexao = sqlite3.connect(str(caminho))
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


# ==================================================
# 2. CRIAÇÃO DAS TABELAS
# ==================================================

def inicializar_banco(caminho):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)

    with closing(conectar(caminho)) as conexao:
        conexao.executescript("""
            CREATE TABLE IF NOT EXISTS veiculos (
                codigo INTEGER PRIMARY KEY,
                marca TEXT NOT NULL,
                modelo TEXT NOT NULL,
                quantidade INTEGER NOT NULL CHECK (quantidade > 0),
                valor_aluguel TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS placas (
                placa TEXT PRIMARY KEY,
                codigo_veiculo INTEGER NOT NULL
                    REFERENCES veiculos(codigo),
                disponivel INTEGER NOT NULL CHECK (disponivel IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS clientes (
                codigo INTEGER PRIMARY KEY,
                nome TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS colaboradores (
                codigo INTEGER PRIMARY KEY,
                nome TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS locacoes (
                codigo INTEGER PRIMARY KEY,
                codigo_cliente INTEGER NOT NULL REFERENCES clientes(codigo),
                codigo_colaborador INTEGER NOT NULL REFERENCES colaboradores(codigo),
                codigo_veiculo INTEGER NOT NULL REFERENCES veiculos(codigo),
                placa TEXT NOT NULL REFERENCES placas(placa),
                dias INTEGER NOT NULL CHECK (dias > 0),
                valor_unitario TEXT NOT NULL,
                situacao TEXT NOT NULL CHECK (situacao IN ('ativa', 'devolvida')),
                valor_aluguel TEXT NOT NULL,
                valor_seguro TEXT NOT NULL,
                valor_total TEXT NOT NULL,
                taxa_desconto TEXT NOT NULL,
                valor_desconto TEXT NOT NULL,
                valor_final TEXT NOT NULL,
                data_locacao TEXT,
                data_devolucao TEXT
            );
        """)

        conexao.commit()


# ==================================================
# 3. SALVAR OS DADOS
# ==================================================

def salvar_estado(caminho, veiculos, clientes, colaboradores, locacoes):
    """Grava os cadastros e operações numa única transação."""

    with closing(conectar(caminho)) as conexao:
        with conexao:

            # Salvar veículos e placas
            for veiculo in veiculos.values():
                conexao.execute("""
                    INSERT INTO veiculos (
                        codigo, marca, modelo, quantidade, valor_aluguel
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(codigo) DO UPDATE SET
                        marca=excluded.marca,
                        modelo=excluded.modelo,
                        quantidade=excluded.quantidade,
                        valor_aluguel=excluded.valor_aluguel
                """, (
                    veiculo["codigo"],
                    veiculo["marca"],
                    veiculo["modelo"],
                    veiculo["quantidade"],
                    str(veiculo["valor_aluguel"])
                ))

                for placa in veiculo["placas"]:
                    conexao.execute("""
                        INSERT INTO placas (
                            placa, codigo_veiculo, disponivel
                        )
                        VALUES (?, ?, ?)
                        ON CONFLICT(placa) DO UPDATE SET
                            codigo_veiculo=excluded.codigo_veiculo,
                            disponivel=excluded.disponivel
                    """, (
                        placa,
                        veiculo["codigo"],
                        int(placa in veiculo["placas_disponiveis"])
                    ))

            # Salvar clientes
            for cliente in clientes.values():
                conexao.execute("""
                    INSERT INTO clientes (codigo, nome)
                    VALUES (?, ?)
                    ON CONFLICT(codigo) DO UPDATE SET
                        nome=excluded.nome
                """, (
                    cliente["codigo"],
                    cliente["nome"]
                ))

            # Salvar colaboradores
            for colaborador in colaboradores.values():
                conexao.execute("""
                    INSERT INTO colaboradores (codigo, nome)
                    VALUES (?, ?)
                    ON CONFLICT(codigo) DO UPDATE SET
                        nome=excluded.nome
                """, (
                    colaborador["codigo"],
                    colaborador["nome"]
                ))

            # Salvar locações
            for locacao in locacoes.values():
                conexao.execute("""
                    INSERT INTO locacoes (
                        codigo,
                        codigo_cliente,
                        codigo_colaborador,
                        codigo_veiculo,
                        placa,
                        dias,
                        valor_unitario,
                        situacao,
                        valor_aluguel,
                        valor_seguro,
                        valor_total,
                        taxa_desconto,
                        valor_desconto,
                        valor_final,
                        data_locacao,
                        data_devolucao
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(codigo) DO UPDATE SET
                        situacao=excluded.situacao,
                        data_devolucao=excluded.data_devolucao
                """, (
                    locacao["codigo"],
                    locacao["codigo_cliente"],
                    locacao["codigo_colaborador"],
                    locacao["codigo_veiculo"],
                    locacao["placa"],
                    locacao["dias"],
                    str(locacao["valor_unitario"]),
                    locacao["situacao"],
                    str(locacao["valor_aluguel"]),
                    str(locacao["valor_seguro"]),
                    str(locacao["valor_total"]),
                    str(locacao["taxa_desconto"]),
                    str(locacao["valor_desconto"]),
                    str(locacao["valor_final"]),
                    locacao.get("data_locacao"),
                    locacao.get("data_devolucao")
                ))


# ==================================================
# 4. RECUPERAR OS DADOS
# ==================================================

def carregar_estado(caminho):

    veiculos = {}
    clientes = {}
    colaboradores = {}
    locacoes = {}

    with closing(conectar(caminho)) as conexao:

        # Recuperar veículos
        for linha in conexao.execute(
            "SELECT * FROM veiculos ORDER BY codigo"
        ):
            codigo = linha["codigo"]

            veiculos[codigo] = {
                "codigo": codigo,
                "marca": linha["marca"],
                "modelo": linha["modelo"],
                "quantidade": linha["quantidade"],
                "valor_aluguel": Decimal(linha["valor_aluguel"]),
                "placas": [],
                "placas_disponiveis": []
            }

        # Recuperar placas
        for linha in conexao.execute(
            "SELECT * FROM placas ORDER BY rowid"
        ):
            veiculo = veiculos[linha["codigo_veiculo"]]
            veiculo["placas"].append(linha["placa"])

            if linha["disponivel"]:
                veiculo["placas_disponiveis"].append(linha["placa"])

        # Recuperar clientes
        for linha in conexao.execute(
            "SELECT * FROM clientes ORDER BY codigo"
        ):
            clientes[linha["codigo"]] = dict(linha)

        # Recuperar colaboradores
        for linha in conexao.execute(
            "SELECT * FROM colaboradores ORDER BY codigo"
        ):
            colaboradores[linha["codigo"]] = dict(linha)

        # Recuperar locações
        campos_monetarios = (
            "valor_unitario",
            "valor_aluguel",
            "valor_seguro",
            "valor_total",
            "taxa_desconto",
            "valor_desconto",
            "valor_final"
        )

        for linha in conexao.execute(
            "SELECT * FROM locacoes ORDER BY codigo"
        ):
            locacao = dict(linha)

            for campo in campos_monetarios:
                locacao[campo] = Decimal(locacao[campo])

            locacoes[locacao["codigo"]] = locacao

    return veiculos, clientes, colaboradores, locacoes
