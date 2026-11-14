
"""Exportação de comprovantes em PDF com ReportLab."""

from pathlib import Path
from funcoes import formatar_moeda


def gerar_pdf(locacao, clientes, colaboradores, veiculos, pasta):

    # Importação da biblioteca responsável pelo PDF.
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    import reportlab

    # Configuração das fontes com suporte a acentos.
    fontes = Path(reportlab.__file__).resolve().parent / "fonts"

    pdfmetrics.registerFont(
        TTFont("Comprovante", str(fontes / "Vera.ttf"))
    )

    pdfmetrics.registerFont(
        TTFont("Comprovante-Bold", str(fontes / "VeraBd.ttf"))
    )

    # Criação da pasta e do caminho do comprovante.
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)

    destino = pasta / f"locacao_{locacao['codigo']:04d}.pdf"

    # Recuperação das informações cadastradas.
    cliente = clientes[locacao["codigo_cliente"]]["nome"]

    colaborador = colaboradores[
        locacao["codigo_colaborador"]
    ]["nome"]

    veiculo = veiculos[locacao["codigo_veiculo"]]

    # Dados que aparecerão no comprovante.
    linhas = [
        ("Número da locação", str(locacao["codigo"])),
        ("Data da locação", locacao.get("data_locacao") or "Não informada"),
        ("Cliente", cliente),
        ("Colaborador", colaborador),
        ("Veículo", f"{veiculo['marca']} {veiculo['modelo']}"),
        ("Placa", locacao["placa"]),
        ("Quantidade de dias", str(locacao["dias"])),
        ("Diária", formatar_moeda(locacao["valor_unitario"])),
        ("Total do aluguel", formatar_moeda(locacao["valor_aluguel"])),
        ("Seguro (25%)", formatar_moeda(locacao["valor_seguro"])),
        ("Total antes do desconto", formatar_moeda(locacao["valor_total"])),
        ("Taxa de desconto", f"{locacao['taxa_desconto'] * 100:.0f}%"),
        ("Desconto", formatar_moeda(locacao["valor_desconto"])),
        ("VALOR FINAL", formatar_moeda(locacao["valor_final"])),
    ]

    # Criação do documento em tamanho A4.
    pdf = canvas.Canvas(str(destino), pagesize=A4)

    largura, altura = A4

    pdf.setTitle(f"Comprovante de locação {locacao['codigo']}")

    # Cabeçalho.
    pdf.setFont("Comprovante-Bold", 18)
    pdf.drawString(50, altura - 65, "LOCADORA DE VEÍCULOS")

    pdf.setFont("Comprovante", 11)
    pdf.drawString(50, altura - 88, "Comprovante de locação")

    pdf.line(50, altura - 105, largura - 50, altura - 105)

    # Preenchimento das informações.
    y = altura - 136

    for rotulo, valor in linhas:

        pdf.setFont(
            "Comprovante-Bold" if rotulo == "VALOR FINAL"
            else "Comprovante",
            10
        )

        pdf.drawString(50, y, f"{rotulo}:")
        pdf.drawString(250, y, str(valor))

        y -= 27

    # Rodapé.
    pdf.line(50, y + 8, largura - 50, y + 8)

    pdf.setFont("Comprovante", 9)

    pdf.drawString(
        50,
        y - 20,
        "Gerado pelo Projeto Integrador - Locadora de Veículos."
    )

    # Finalização do documento.
    pdf.save()

    return destino
