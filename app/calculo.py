"""Regra do cliente: (preço correto − preço lançado) × quantidade.

Positivo: o produto correto era mais caro (a loja deixou de receber).
Negativo: o lançado era mais caro (o cliente pagou a mais).
A quantidade pode ser inteira (unidades) ou em kg, com até 3 casas decimais.
"""
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CENTAVO = Decimal("0.01")
QTD_MAXIMA = Decimal("9999")
_PADRAO_QTD = re.compile(r"^\d+([.,]\d{1,3})?$")


def calcular_diferenca(preco_correto, preco_lancado, quantidade) -> Decimal:
    valor = (Decimal(preco_correto) - Decimal(preco_lancado)) * Decimal(quantidade)
    return valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)


def ler_quantidade(texto) -> Decimal | None:
    """Aceita '3', '1,5' ou '1.250'. Devolve None se for inválida ou não positiva."""
    texto = str(texto or "").strip()
    if not _PADRAO_QTD.match(texto):
        return None
    try:
        qtd = Decimal(texto.replace(",", "."))
    except InvalidOperation:
        return None
    if qtd <= 0 or qtd > QTD_MAXIMA:
        return None
    return qtd
