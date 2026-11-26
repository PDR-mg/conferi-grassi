"""Filtros de exibição em português: dinheiro, quantidade e URL da imagem."""
from decimal import Decimal

from django import template
from django.conf import settings

register = template.Library()


def _numero_br(valor: Decimal, casas: int = 2) -> str:
    texto = f"{abs(valor):,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


@register.filter
def brl(valor):
    """12 → 'R$ 12,00'; -3 → '− R$ 3,00'."""
    if valor is None or valor == "":
        valor = Decimal("0")
    valor = Decimal(str(valor)).quantize(Decimal("0.01"))
    sinal = "− " if valor < 0 else ""
    return f"{sinal}R$ {_numero_br(valor)}"


@register.filter
def qtd(valor):
    """3.000 → '3'; 1.500 → '1,5'."""
    if valor is None:
        return ""
    texto = f"{Decimal(str(valor)):.3f}".rstrip("0").rstrip(".")
    return texto.replace(".", ",") or "0"


@register.filter
def preco_input(valor):
    """Valor para atributos data-* do JavaScript (ponto decimal)."""
    return f"{Decimal(str(valor)):.2f}"


@register.filter
def imagem_url(nome):
    """Recebe o caminho guardado no banco (FieldFile ou texto) e devolve a URL."""
    nome = getattr(nome, "name", nome) or ""
    if not nome:
        return ""
    return settings.MEDIA_URL + str(nome)


@register.filter
def sinal(valor):
    """Classe CSS conforme o valor: perda (positivo), a-mais (negativo) ou zero."""
    if valor is None:
        return "zero"
    valor = Decimal(str(valor))
    return "perda" if valor > 0 else "a-mais" if valor < 0 else "zero"
