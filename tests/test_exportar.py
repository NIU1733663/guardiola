import pytest

from app.db import get_db, init_db

CAPCALERA = "data;tipus;categoria;descripcio;import"


@pytest.fixture(autouse=True)
def preparar(app):
    with app.app_context():
        init_db()


def _moviment(app, nom_categoria, import_centims, data, descripcio):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO moviment "
            "(tipus, import_centims, data, categoria_id, descripcio) "
            "SELECT tipus, ?, ?, id, ? FROM categoria WHERE nom = ?",
            (import_centims, data, descripcio, nom_categoria),
        )
        db.commit()


def _linies(resposta):
    assert resposta.status_code == 200
    return resposta.data.decode("utf-8").splitlines()


def test_rf27_exportar_els_moviments_d_un_mes(client, app):
    _moviment(app, "Transport", 1250, "2026-12-02", "Abonament T-Jove")
    _moviment(app, "Feina", 123456, "2026-12-01", "Nòmina")
    _moviment(app, "Oci", 5, "2026-12-01", None)
    _moviment(app, "Oci", 999, "2026-11-30", "Altre mes")

    resposta = client.get("/exportar?mes=2026-12")

    assert resposta.headers["Content-Type"] == "text/csv; charset=utf-8"
    disposicio = resposta.headers["Content-Disposition"]
    assert disposicio == 'attachment; filename="moviments_2026-12.csv"'
    assert _linies(resposta) == [
        CAPCALERA,
        "2026-12-02;despesa;Transport;Abonament T-Jove;12,50",
        "2026-12-01;despesa;Oci;;0,05",
        "2026-12-01;ingres;Feina;Nòmina;1234,56",
    ]


def test_rf27_exportar_un_mes_sense_moviments(client):
    assert _linies(client.get("/exportar?mes=2027-01")) == [CAPCALERA]


def test_rf27_el_separador_dins_la_descripcio_s_escapa(client, app):
    _moviment(app, "Oci", 1000, "2026-12-05", "Cinema; crispetes")

    linies = _linies(client.get("/exportar?mes=2026-12"))

    assert linies[1] == '2026-12-05;despesa;Oci;"Cinema; crispetes";10,00'


def test_rf27_boto_exportar_al_menu_amb_el_mes_seleccionat(client):
    for ruta in ("/dashboard", "/pressupostos", "/moviments"):
        cos = client.get(f"{ruta}?mes=2026-11").get_data(as_text=True)
        assert '<a href="/exportar?mes=2026-11">Exportar CSV</a>' in cos
    cos = client.get("/categories").get_data(as_text=True)
    assert '<a href="/exportar">Exportar CSV</a>' in cos


def test_rf27_mes_invalid_mostra_avis(client):
    resposta = client.get("/exportar?mes=2026-13", follow_redirects=True)

    assert "Mes no vàlid" in resposta.get_data(as_text=True)
