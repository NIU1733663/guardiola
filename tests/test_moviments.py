import sqlite3
from datetime import date

import pytest

from app.db import get_db, init_db


def test_rf06_formulari_nou_moviment_agrupa_categories_per_tipus(client, app):
    with app.app_context():
        init_db()

    resposta = client.get("/moviments/nou")

    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    for camp in ("tipus", "import", "data", "categoria", "descripcio"):
        assert f'name="{camp}"' in cos
    assert '<optgroup label="Ingressos">' in cos
    assert '<optgroup label="Despeses">' in cos
    assert cos.find("Feina") > cos.find("Ingressos")
    assert cos.find("Feina") < cos.find("Despeses")
    assert cos.find("Transport") > cos.find("Despeses")


def test_rf06_registrar_una_despesa_valida(client, app):
    with app.app_context():
        init_db()
        categoria_id = get_db().execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Transport", "despesa"),
        ).fetchone()["id"]

    resposta = client.post(
        "/moviments/nou",
        data={
            "tipus": "despesa",
            "import": "12,50",
            "data": "02/12/2026",
            "categoria": str(categoria_id),
            "descripcio": "Abonament T-Jove",
        },
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/moviments"

    with app.app_context():
        moviment = get_db().execute(
            "SELECT tipus, import_centims, data, categoria_id, descripcio "
            "FROM moviment WHERE descripcio = ?",
            ("Abonament T-Jove",),
        ).fetchone()
        assert moviment is not None
        assert moviment["tipus"] == "despesa"
        assert moviment["import_centims"] == 1250
        assert moviment["data"] == "2026-12-02"
        assert moviment["categoria_id"] == categoria_id

    resposta = client.get("/moviments")
    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert "-12,50 €" in cos
    assert "Abonament T-Jove" in cos
    assert "02/12/2026" in cos
    assert "Transport" in cos


@pytest.mark.parametrize(
    "import_text,data_text,categoria_nom,missatge",
    [
        ("0", "02/12/2026", "Transport", "L'import ha de ser més gran que 0"),
        ("-5", "02/12/2026", "Transport", "L'import ha de ser més gran que 0"),
        ("12,345", "02/12/2026", "Transport", "L'import admet com a màxim 2 decimals"),
        ("2000000", "02/12/2026", "Transport", "L'import no pot superar 1.000.000 €"),
        ("12,50", "31/02/2026", "Transport", "La data no és vàlida"),
        ("12,50", "02/12/2026", "Inexistent", "La categoria no existeix"),
        ("12,50", "02/12/2026", "Feina", "El tipus no coincideix amb la categoria"),
    ],
)
def test_rf07_rebutjar_moviments_amb_dades_invalides(
    client, app, import_text, data_text, categoria_nom, missatge
):
    with app.app_context():
        init_db()
        db = get_db()
        if categoria_nom == "Inexistent":
            categoria_id = 999999
        else:
            row = db.execute(
                "SELECT id FROM categoria WHERE nom = ? LIMIT 1",
                (categoria_nom,),
            ).fetchone()
            categoria_id = row["id"]

    resposta = client.post(
        "/moviments/nou",
        data={
            "tipus": "despesa",
            "import": import_text,
            "data": data_text,
            "categoria": str(categoria_id),
            "descripcio": "",
        },
    )

    assert resposta.status_code == 400
    cos = resposta.get_data(as_text=True)
    assert missatge in cos or missatge.replace("'", "&#39;") in cos
    # conservar valors introduïts (almenys import i data)
    assert import_text in cos or import_text.replace(",", ",") in cos
    assert data_text in cos

    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) AS c FROM moviment").fetchone()["c"]
        assert count == 0


def test_rf07_rebutjar_id_categoria_fora_de_rang(client, app):
    with app.app_context():
        init_db()

    resposta = client.post(
        "/moviments/nou",
        data={
            "tipus": "despesa",
            "import": "12,50",
            "data": "02/12/2026",
            "categoria": "99999999999999999999999",
            "descripcio": "",
        },
    )

    assert resposta.status_code == 400
    cos = resposta.get_data(as_text=True)
    assert "La categoria no existeix" in cos
    assert "12,50" in cos

    with app.app_context():
        count = get_db().execute("SELECT COUNT(*) AS c FROM moviment").fetchone()["c"]
        assert count == 0
