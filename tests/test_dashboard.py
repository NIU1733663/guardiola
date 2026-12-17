import re
import time
from datetime import date

import pytest

from app.blueprints import dashboard
from app.db import get_db, init_db


class DataFixa(date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 17)


@pytest.fixture(autouse=True)
def preparar(app, monkeypatch):
    monkeypatch.setattr(dashboard, "date", DataFixa)
    with app.app_context():
        init_db()


def _moviment(app, nom_categoria, import_centims, data, descripcio=None):
    with app.app_context():
        db = get_db()
        categoria = db.execute(
            "SELECT id, tipus FROM categoria WHERE nom = ?", (nom_categoria,)
        ).fetchone()
        db.execute(
            "INSERT INTO moviment "
            "(tipus, import_centims, data, categoria_id, descripcio) "
            "VALUES (?, ?, ?, ?, ?)",
            (categoria["tipus"], import_centims, data, categoria["id"], descripcio),
        )
        db.commit()


def _targetes(resposta):
    assert resposta.status_code == 200
    return dict(
        re.findall(
            r'<h2>([^<]+)</h2>\s*<p class="targeta-import">([^<]+)</p>',
            resposta.get_data(as_text=True),
        )
    )


def _preparar_resum(app):
    _moviment(app, "Feina", 300000, "2026-11-10")
    _moviment(app, "Oci", 4345, "2026-11-20")
    _moviment(app, "Feina", 64000, "2026-12-01")
    _moviment(app, "Menjar", 41235, "2026-12-10")


def test_rf14_calcul_del_resum_del_mes(client, app):
    _preparar_resum(app)

    assert _targetes(client.get("/dashboard?mes=2026-12")) == {
        "Ingressos del mes": "640,00 €",
        "Despeses del mes": "412,35 €",
        "Saldo del mes": "227,65 €",
        "Saldo acumulat": "3.184,20 €",
    }


def test_rf14_mes_sense_moviments(client):
    targetes = _targetes(client.get("/dashboard?mes=2027-01"))

    assert targetes["Ingressos del mes"] == "0,00 €"
    assert targetes["Despeses del mes"] == "0,00 €"
    assert targetes["Saldo del mes"] == "0,00 €"


def test_rf15_mes_per_defecte(client, app):
    _preparar_resum(app)

    resposta = client.get("/dashboard")

    assert "Resum del mes 2026-12" in resposta.get_data(as_text=True)
    assert _targetes(resposta)["Ingressos del mes"] == "640,00 €"


@pytest.mark.parametrize("mes", ["2026-13", "2026-1", "desembre"])
def test_rf15_mes_amb_format_invalid(client, mes):
    resposta = client.get(f"/dashboard?mes={mes}", follow_redirects=True)

    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert "Mes no vàlid" in cos
    assert "Resum del mes 2026-12" in cos


def _dades_formulari(app, **canvis):
    with app.app_context():
        transport = get_db().execute(
            "SELECT id FROM categoria WHERE nom = ?", ("Transport",)
        ).fetchone()["id"]
    return {
        "tipus": "despesa",
        "import": "12,50",
        "data": "02/12/2026",
        "categoria": str(transport),
        "descripcio": "Abonament T-Jove",
        **canvis,
    }


def test_rf06_crear_un_moviment_des_del_dashboard(client, app):
    cos = client.get("/dashboard?mes=2026-12").get_data(as_text=True)
    accio = "/moviments/nou?torna=dashboard"
    assert f'action="{accio}"' in cos

    resposta = client.post(accio, data=_dades_formulari(app))

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/dashboard?mes=2026-12"
    resposta = client.get(resposta.headers["Location"])
    assert _targetes(resposta)["Despeses del mes"] == "12,50 €"
    cos = resposta.get_data(as_text=True)
    assert "Abonament T-Jove" in cos
    assert "-12,50 €" in cos


def test_rf07_error_des_del_dashboard_retorna_el_formulari(client, app):
    resposta = client.post(
        "/moviments/nou?torna=dashboard",
        data=_dades_formulari(app, data="31/02/2026"),
    )

    assert resposta.status_code == 400
    assert "La data no és vàlida" in resposta.get_data(as_text=True)


def test_rf10_dashboard_mostra_els_5_ultims_moviments_del_mes(client, app):
    for dia in range(1, 8):
        _moviment(app, "Oci", 100, f"2026-12-{dia:02d}", f"Despesa {dia}")
    _moviment(app, "Oci", 100, "2027-01-01", "Altre mes")

    cos = client.get("/dashboard?mes=2026-12").get_data(as_text=True)

    posicions = [cos.find(f"Despesa {dia}<") for dia in (7, 6, 5, 4, 3)]
    assert -1 not in posicions
    assert posicions == sorted(posicions)
    assert "Despesa 2<" not in cos
    assert "Altre mes" not in cos


def test_rf14_esborrar_des_del_dashboard_actualitza_el_resum(client, app):
    _moviment(app, "Oci", 3500, "2026-12-05", "Cinema")
    cos = client.get("/dashboard?mes=2026-12").get_data(as_text=True)
    assert 'href="/moviments/1/editar?torna=dashboard"' in cos
    assert 'action="/moviments/1/esborrar?torna=dashboard"' in cos

    resposta = client.post(
        "/moviments/1/esborrar?torna=dashboard", follow_redirects=True
    )

    assert resposta.request.path == "/dashboard"
    assert "Cinema" not in resposta.get_data(as_text=True)
    assert _targetes(resposta)["Despeses del mes"] == "0,00 €"


def test_rf24_rf26_dades_del_grafic_per_categoria(client, app):
    _moviment(app, "Oci", 3000, "2026-12-01")
    _moviment(app, "Oci", 500, "2026-12-31")
    _moviment(app, "Transport", 2000, "2026-12-10")
    _moviment(app, "Feina", 64000, "2026-12-10")
    _moviment(app, "Menjar", 999, "2026-11-30")
    with app.app_context():
        colors = dict(
            tuple(fila) for fila in get_db().execute("SELECT nom, color FROM categoria")
        )

    resposta = client.get("/api/dashboard?mes=2026-12")

    assert resposta.status_code == 200
    assert resposta.is_json
    assert resposta.json["per_categoria"] == [
        {"categoria": "Oci", "color": colors["Oci"], "total_centims": 3500},
        {"categoria": "Transport", "color": colors["Transport"], "total_centims": 2000},
    ]


def test_rf25_rf26_evolucio_dels_ultims_6_mesos_amb_mesos_buits(client, app):
    _moviment(app, "Feina", 64000, "2026-12-01")
    _moviment(app, "Oci", 3500, "2026-12-31")
    _moviment(app, "Oci", 1000, "2026-09-15")
    _moviment(app, "Oci", 7777, "2026-06-30")

    evolucio = client.get("/api/dashboard?mes=2026-12").json["evolucio"]

    assert evolucio == [
        {"mes": "2026-07", "ingressos": 0, "despeses": 0},
        {"mes": "2026-08", "ingressos": 0, "despeses": 0},
        {"mes": "2026-09", "ingressos": 0, "despeses": 1000},
        {"mes": "2026-10", "ingressos": 0, "despeses": 0},
        {"mes": "2026-11", "ingressos": 0, "despeses": 0},
        {"mes": "2026-12", "ingressos": 64000, "despeses": 3500},
    ]


def test_rf25_evolucio_amb_canvi_d_any(client):
    evolucio = client.get("/api/dashboard?mes=2027-02").json["evolucio"]

    assert [fila["mes"] for fila in evolucio] == [
        "2026-09", "2026-10", "2026-11", "2026-12", "2027-01", "2027-02",
    ]


def test_rf26_mes_invalid_retorna_400(client):
    assert client.get("/api/dashboard?mes=2026-13").status_code == 400


MISSATGE_SENSE_DESPESES = "Encara no hi ha despeses aquest mes"


def test_rf24_mes_sense_despeses(client, app):
    _moviment(app, "Oci", 3500, "2026-12-05")
    _moviment(app, "Feina", 64000, "2027-01-05")

    cos = client.get("/dashboard?mes=2027-01").get_data(as_text=True)

    assert MISSATGE_SENSE_DESPESES in cos
    assert 'id="grafic-categories"' not in cos
    assert 'id="grafic-evolucio"' in cos


def test_rf24_rf25_mes_amb_despeses_mostra_els_dos_grafics(client, app):
    _moviment(app, "Oci", 3500, "2026-12-05")

    cos = client.get("/dashboard?mes=2026-12").get_data(as_text=True)

    assert MISSATGE_SENSE_DESPESES not in cos
    assert 'id="grafic-categories"' in cos
    assert 'id="grafic-evolucio"' in cos
    assert 'data-url="/api/dashboard?mes=2026-12"' in cos
    assert "https://cdn.jsdelivr.net/npm/chart.js@" in cos
    assert client.get("/static/js/dashboard.js").status_code == 200


def test_rnf08_dashboard_amb_5000_moviments_en_menys_de_500_ms(client, app):
    with app.app_context():
        db = get_db()
        categories = db.execute("SELECT id, tipus FROM categoria").fetchall()
        files = []
        for i in range(5000):
            categoria = categories[i % len(categories)]
            data = f"2026-{i % 12 + 1:02d}-{i % 28 + 1:02d}"
            files.append((categoria["tipus"], 100 + i, data, categoria["id"]))
        db.executemany(
            "INSERT INTO moviment (tipus, import_centims, data, categoria_id) "
            "VALUES (?, ?, ?, ?)",
            files,
        )
        db.execute(
            "INSERT INTO pressupost (categoria_id, mes, limit_centims) "
            "SELECT id, '2026-12', 10000 FROM categoria WHERE tipus = 'despesa'"
        )
        db.commit()

    inici = time.perf_counter()
    resposta = client.get("/dashboard?mes=2026-12")
    durada = time.perf_counter() - inici

    assert resposta.status_code == 200
    assert durada < 0.5
