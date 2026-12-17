from datetime import date

import pytest

from app.blueprints import objectius
from app.consultes import resum_mes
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


def _aportar(client, import_, data="17/12/2026", objectiu_id=1, **opcions):
    return client.post(
        f"/objectius/{objectiu_id}/aportacions",
        data={"import": import_, "data": data},
        **opcions,
    )


def test_rf21_registrar_aportacions(client, app):
    _crear_objectiu(client)

    for import_ in ("50,00", "25,00"):
        assert _aportar(client, import_).status_code == 302

    with app.app_context():
        files = get_db().execute(
            "SELECT objectiu_id, import_centims, data FROM aportacio ORDER BY id"
        ).fetchall()
    assert [tuple(fila) for fila in files] == [
        (1, 5000, "2026-12-17"),
        (1, 2500, "2026-12-17"),
    ]


@pytest.mark.parametrize(
    "import_,data,missatge",
    [
        ("0", "17/12/2026", "L'import ha de ser més gran que 0"),
        ("-5", "17/12/2026", "L'import ha de ser més gran que 0"),
        ("50,00", "31/02/2026", "La data no és vàlida"),
    ],
)
def test_rf21_aportacio_invalida_es_rebutja(client, app, import_, data, missatge):
    _crear_objectiu(client)

    resposta = _aportar(client, import_, data)

    assert resposta.status_code == 400
    cos = _text(resposta)
    assert missatge in cos
    assert f'value="{import_}"' in cos
    assert f'value="{data}"' in cos
    assert _total(app, "aportacio") == 0


def test_rf21_objectiu_inexistent_retorna_404(client):
    assert _aportar(client, "50,00", objectiu_id=9999).status_code == 404


def test_rf20_un_objectiu_nou_te_un_progres_del_0(client):
    _crear_objectiu(client, data_limit="30/06/2027")

    cos = _text(client.get("/objectius"))

    assert "<strong>0 %</strong>" in cos
    assert "Assolit" not in cos


def test_rf21_rf22_aportacions_i_percentatge_assolit(client):
    _crear_objectiu(client)
    _crear_objectiu(client, nom="Portàtil", import_="800,00")
    _aportar(client, "50,00")

    resposta = _aportar(client, "25,00", follow_redirects=True)

    cos = _text(resposta)
    assert "75,00 € de 300,00 €" in cos
    assert "<strong>25 %</strong>" in cos
    assert "width: 25%" in cos
    assert "0,00 € de 800,00 €" in cos
    assert "Assolit" not in cos


def test_rf22_objectiu_assolit(client):
    _crear_objectiu(client)
    _aportar(client, "280,00")

    cos = _text(_aportar(client, "40,00", follow_redirects=True))

    assert "Assolit" in cos
    assert "320,00 € de 300,00 €" in cos
    assert "width: 100%" in cos


def test_rf22_assolit_amb_l_import_exacte_i_no_abans(client):
    _crear_objectiu(client)

    cos = _text(_aportar(client, "299,99", follow_redirects=True))
    assert "<strong>99 %</strong>" in cos
    assert "Assolit" not in cos

    assert "Assolit" in _text(_aportar(client, "0,01", follow_redirects=True))


def test_rf23_les_aportacions_no_modifiquen_el_saldo(client, app):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO moviment (tipus, import_centims, data, categoria_id) "
            "SELECT tipus, 64000, '2026-12-01', id FROM categoria WHERE nom = 'Feina'"
        )
        db.execute(
            "INSERT INTO moviment (tipus, import_centims, data, categoria_id) "
            "SELECT tipus, 41235, '2026-12-10', id FROM categoria WHERE nom = 'Oci'"
        )
        db.commit()
        abans = resum_mes(db, "2026-12")
    assert abans["saldo"] == 22765
    _crear_objectiu(client)

    assert _aportar(client, "50,00").status_code == 302

    with app.app_context():
        assert resum_mes(get_db(), "2026-12") == abans
    assert "227,65 €" in _text(client.get("/dashboard?mes=2026-12"))
    assert _files_de_moviments(app) == 2


def _files_de_moviments(app):
    with app.app_context():
        return get_db().execute("SELECT COUNT(*) FROM moviment").fetchone()[0]
