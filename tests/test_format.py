import pytest
from flask import render_template_string

from app.format import centims_a_text, data_a_iso, iso_a_data, text_a_centims


def _missatge_error(funcio, valor):
    with pytest.raises(ValueError) as informacio:
        funcio(valor)
    return str(informacio.value)


@pytest.mark.parametrize(
    ("text", "esperat"),
    [
        ("12,50", 1250),
        ("12", 1200),
        ("12,5", 1250),
        ("0,01", 1),
        ("1.234,56", 123456),
        ("1.000.000,00", 100000000),
    ],
)
def test_rnf02_text_a_centims_converteix_import(text, esperat):
    assert text_a_centims(text) == esperat


def test_rf07_import_zero_es_rebutja():
    assert _missatge_error(text_a_centims, "0") == "L'import ha de ser més gran que 0"


def test_rf07_import_negatiu_es_rebutja():
    assert _missatge_error(text_a_centims, "-5") == "L'import ha de ser més gran que 0"


def test_rf07_import_mes_de_dos_decimals_es_rebutja():
    assert (
        _missatge_error(text_a_centims, "12,345")
        == "L'import admet com a màxim 2 decimals"
    )


def test_rf07_import_supera_maxim_es_rebutja():
    assert (
        _missatge_error(text_a_centims, "2000000")
        == "L'import no pot superar 1.000.000 €"
    )


def test_rf07_import_no_numeric_es_rebutja():
    assert _missatge_error(text_a_centims, "abc") == "L'import no és vàlid"


@pytest.mark.parametrize(
    ("centims", "esperat"),
    [
        (123456, "1.234,56 €"),
        (1250, "12,50 €"),
        (5, "0,05 €"),
        (100000000, "1.000.000,00 €"),
        (-1250, "-12,50 €"),
    ],
)
def test_rnf02_centims_a_text_format_euros(centims, esperat):
    assert centims_a_text(centims) == esperat


def test_rnf02_filtre_euros_registrat(app):
    with app.app_context():
        resultat = render_template_string("{{ import_|euros }}", import_=123456)

    assert resultat == "1.234,56 €"


def test_rnf06_data_a_iso_converteix_data():
    assert data_a_iso("02/12/2026") == "2026-12-02"


def test_rnf06_iso_a_data_converteix_data():
    assert iso_a_data("2026-12-02") == "02/12/2026"


@pytest.mark.parametrize("data", ["31/02/2026", "2/12/2026", "02-12-2026"])
def test_rf07_data_invalida_es_rebutja(data):
    assert _missatge_error(data_a_iso, data) == "La data no és vàlida"


@pytest.mark.parametrize("data", ["2026-02-31", "2026-2-3", "02/12/2026"])
def test_rf07_data_iso_invalida_es_rebutja(data):
    assert _missatge_error(iso_a_data, data) == "La data no és vàlida"
