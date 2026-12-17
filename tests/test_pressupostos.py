import pytest

from app.db import get_db, init_db

URL = "/pressupostos?mes=2026-12"


@pytest.fixture(autouse=True)
def preparar(app):
    with app.app_context():
        init_db()


def _id_categoria(app, nom):
    with app.app_context():
        return get_db().execute(
            "SELECT id FROM categoria WHERE nom = ?", (nom,)
        ).fetchone()["id"]


def _assignar(client, app, nom, limit, **opcions):
    dades = {"categoria": str(_id_categoria(app, nom)), "limit": limit}
    return client.post(URL, data=dades, **opcions)


def _limits(app):
    with app.app_context():
        files = get_db().execute(
            "SELECT c.nom, p.mes, p.limit_centims FROM pressupost p "
            "JOIN categoria c ON c.id = p.categoria_id"
        ).fetchall()
        return [tuple(fila) for fila in files]


def _text(resposta):
    return resposta.get_data(as_text=True).replace("&#39;", "'")


def test_rf16_assignar_un_pressupost(client, app):
    resposta = _assignar(client, app, "Oci", "100,00", follow_redirects=True)

    assert resposta.status_code == 200
    assert "Límit: 100,00 €" in _text(resposta)
    assert _limits(app) == [("Oci", "2026-12", 10000)]


def test_rf16_nomes_un_pressupost_per_categoria_i_mes(client, app):
    _assignar(client, app, "Oci", "100,00")

    resposta = _assignar(client, app, "Oci", "120,00", follow_redirects=True)

    assert "Límit: 120,00 €" in _text(resposta)
    assert _limits(app) == [("Oci", "2026-12", 12000)]


def test_rf16_no_es_pot_assignar_a_una_categoria_d_ingres(client, app):
    resposta = _assignar(client, app, "Feina", "100,00")

    assert resposta.status_code == 400
    assert "Només es poden pressupostar categories de despesa" in _text(resposta)
    assert _limits(app) == []


@pytest.mark.parametrize("limit", ["0", "-5"])
def test_rf16_limit_no_positiu_es_rebutja(client, app, limit):
    resposta = _assignar(client, app, "Oci", limit)

    assert resposta.status_code == 400
    assert "L'import ha de ser més gran que 0" in _text(resposta)
    assert f'value="{limit}"' in _text(resposta)
    assert _limits(app) == []


def test_rf16_categoria_inexistent_es_rebutja(client, app):
    for categoria in ("9999", "", "abc", str(10**20)):
        resposta = client.post(URL, data={"categoria": categoria, "limit": "10"})
        assert resposta.status_code == 400
        assert "La categoria no existeix" in _text(resposta)


def test_rf16_eliminar_un_pressupost(client, app):
    _assignar(client, app, "Oci", "100,00")
    _assignar(client, app, "Transport", "40,00")

    resposta = client.post(
        URL,
        data={"categoria": str(_id_categoria(app, "Oci")), "accio": "eliminar"},
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    assert _limits(app) == [("Transport", "2026-12", 4000)]


def test_rf16_mes_invalid_mostra_avis(client):
    resposta = client.get("/pressupostos?mes=2026-13", follow_redirects=True)

    assert resposta.status_code == 200
    assert "Mes no vàlid" in _text(resposta)
