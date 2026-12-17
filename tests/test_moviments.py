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
