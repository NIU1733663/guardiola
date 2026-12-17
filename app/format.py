import re
from datetime import datetime

MAXIM_CENTIMS = 100000000

MISSATGE_IMPORT_POSITIU = "L'import ha de ser més gran que 0"
MISSATGE_IMPORT_DECIMALS = "L'import admet com a màxim 2 decimals"
MISSATGE_IMPORT_MAXIM = "L'import no pot superar 1.000.000 €"
MISSATGE_IMPORT_INVALID = "L'import no és vàlid"
MISSATGE_DATA_INVALIDA = "La data no és vàlida"

_PATRO_IMPORT = re.compile(r"(\d{1,3}(?:\.\d{3})*|\d+)(?:,(\d+))?")


def text_a_centims(text):
    valor = str(text).strip()
    negatiu = valor.startswith("-")
    if negatiu:
        valor = valor[1:].strip()

    coincidencia = _PATRO_IMPORT.fullmatch(valor)
    if coincidencia is None:
        raise ValueError(MISSATGE_IMPORT_INVALID)

    enters, decimals = coincidencia.groups()
    enters = enters.replace(".", "")
    if decimals is not None and len(decimals) > 2:
        raise ValueError(MISSATGE_IMPORT_DECIMALS)

    centims = int(enters) * 100
    if decimals is not None:
        centims += int(decimals.ljust(2, "0"))

    if negatiu or centims == 0:
        raise ValueError(MISSATGE_IMPORT_POSITIU)
    if centims > MAXIM_CENTIMS:
        raise ValueError(MISSATGE_IMPORT_MAXIM)

    return centims


def centims_a_text(centims):
    valor = abs(centims)
    signe = "-" if centims < 0 else ""
    enters = format(valor // 100, ",").replace(",", ".")
    return f"{signe}{enters},{valor % 100:02d} €"


def centims_a_decimal(centims):
    """Import sense símbol ni separador de milers (per al CSV): 123456 -> "1234,56"."""
    return f"{centims // 100},{centims % 100:02d}"


def _converter_data(text, format_entrada, format_sortida):
    try:
        data = datetime.strptime(text, format_entrada)
    except (TypeError, ValueError):
        raise ValueError(MISSATGE_DATA_INVALIDA) from None
    if data.strftime(format_entrada) != text:
        raise ValueError(MISSATGE_DATA_INVALIDA)
    return data.strftime(format_sortida)


def es_mes_valid(text):
    try:
        mes = datetime.strptime(text, "%Y-%m")
    except (TypeError, ValueError):
        return False
    return f"{mes.year:04d}-{mes.month:02d}" == text


def data_a_iso(data):
    return _converter_data(data, "%d/%m/%Y", "%Y-%m-%d")


def iso_a_data(data):
    return _converter_data(data, "%Y-%m-%d", "%d/%m/%Y")
