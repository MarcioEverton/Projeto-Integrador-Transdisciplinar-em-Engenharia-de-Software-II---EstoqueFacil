"""Funções auxiliares de data, texto e formatação."""
import unicodedata
from datetime import datetime, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

FUSO_BRASIL = ZoneInfo("America/Sao_Paulo")


def agora_utc():
    """Data e hora atual em UTC, sem fuso, para gravar no banco."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def normalizar_texto(texto):
    """Remove acentos e deixa em minúsculas: 'Água Sanitária' vira 'agua sanitaria'."""
    decomposto = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in decomposto if not unicodedata.combining(c)).lower().strip()


def formatar_data_hora(valor):
    if valor is None:
        return "-"
    local = valor.replace(tzinfo=timezone.utc).astimezone(FUSO_BRASIL)
    return local.strftime("%d/%m/%Y %H:%M")


def formatar_moeda(valor):
    valor = Decimal(valor or 0).quantize(Decimal("0.01"))
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")
