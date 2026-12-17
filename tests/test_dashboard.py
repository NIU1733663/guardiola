import re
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
