from datetime import date

import pytest

from app.blueprints import objectius
from app.db import get_db, init_db


class DataFixa(date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 17)


@pytest.fixture(autouse=True)
def preparar(app, monkeypatch):
    monkeypatch.setattr(objectius, "date", DataFixa)
    with app.app_context():
        init_db()


def _text(resposta):
    return resposta.get_data(as_text=True).replace("&#39;", "'")


def _crear_objectiu(client, nom="Viatge a Roma", import_="300,00", data_limit=""):
    return client.post(
        "/objectius/nou",
        data={"nom": nom, "import": import_, "data_limit": data_limit},
    )


def _total(app, taula):
    consultes = {
        "objectiu_estalvi": "SELECT COUNT(*) FROM objectiu_estalvi",
        "aportacio": "SELECT COUNT(*) FROM aportacio",
    }
    with app.app_context():
        return get_db().execute(consultes[taula]).fetchone()[0]


def test_rf20_crear_un_objectiu_d_estalvi(client):
    assert client.get("/objectius/nou").status_code == 200

    resposta = _crear_objectiu(client, data_limit="30/06/2027")

    assert resposta.status_code == 302
    cos = _text(client.get("/objectius"))
    assert "Viatge a Roma" in cos
    assert "300,00 €" in cos
    assert "30/06/2027" in cos


def test_rf20_la_data_limit_es_opcional(client, app):
    assert _crear_objectiu(client).status_code == 302
    assert _total(app, "objectiu_estalvi") == 1
    assert "Data límit" not in _text(client.get("/objectius"))


@pytest.mark.parametrize("data_limit", ["01/12/2026", "17/12/2026"])
def test_rf20_rebutjar_una_data_limit_passada(client, app, data_limit):
    resposta = _crear_objectiu(client, nom="Portàtil", data_limit=data_limit)

    assert resposta.status_code == 400
    cos = _text(resposta)
    assert "La data límit ha de ser posterior a avui" in cos
    assert 'value="Portàtil"' in cos
    assert _total(app, "objectiu_estalvi") == 0


@pytest.mark.parametrize(
    "canvis,missatge",
    [
        ({"nom": "  "}, "El nom és obligatori"),
        ({"import_": "0"}, "L'import ha de ser més gran que 0"),
        ({"data_limit": "31/02/2027"}, "La data no és vàlida"),
    ],
)
def test_rf20_rebutjar_dades_invalides(client, app, canvis, missatge):
    resposta = _crear_objectiu(client, **canvis)

    assert resposta.status_code == 400
    assert missatge in _text(resposta)
    assert _total(app, "objectiu_estalvi") == 0
