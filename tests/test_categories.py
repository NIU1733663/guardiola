from app.db import get_db, init_db


def test_rf01_categories_precarregades_en_el_primer_inici(app):
    with app.app_context():
        init_db()
        categories = get_db().execute(
            "SELECT nom, tipus, color FROM categoria"
        ).fetchall()

        ingressos = [c["nom"] for c in categories if c["tipus"] == "ingres"]
        despeses = [c["nom"] for c in categories if c["tipus"] == "despesa"]

        assert len(ingressos) == 4
        assert len(despeses) == 6
        assert set(ingressos) == {
            "Feina",
            "Beca",
            "Classes particulars",
            "Altres ingressos",
        }
        assert set(despeses) == {
            "Menjar",
            "Transport",
            "Oci",
            "Menjar fora",
            "Estudis",
            "Altres despeses",
        }
        assert all(
            c["color"].startswith("#") and len(c["color"]) == 7
            for c in categories
        )


def test_rf01_categories_no_es_reafegeixen_en_inicialitzar_dues_vegades(app):
    with app.app_context():
        init_db()
        db = get_db()
        db.execute("DELETE FROM categoria WHERE nom = ?", ("Oci",))
        db.commit()

        init_db()

        noms = [row["nom"] for row in db.execute("SELECT nom FROM categoria")]
        assert len(noms) == 9
        assert "Oci" not in noms


def test_rnf06_categories_mostra_menu_principal(client):
    resposta = client.get("/categories")

    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert "Dashboard" in cos
    assert "Moviments" in cos
    assert "Categories" in cos
    assert 'href="/dashboard"' in cos
    assert 'href="/moviments"' in cos
    assert 'href="/categories"' in cos


def test_rf02_llistat_categories_separat_i_ordenat(client, app):
    with app.app_context():
        init_db()

    resposta = client.get("/categories")

    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert "Ingressos" in cos
    assert "Despeses" in cos
    for nom in [
        "Feina",
        "Beca",
        "Classes particulars",
        "Altres ingressos",
        "Menjar",
        "Transport",
        "Oci",
        "Menjar fora",
        "Estudis",
        "Altres despeses",
    ]:
        assert nom in cos

    pos_ingressos = cos.find("Ingressos")
    pos_despeses = cos.find("Despeses")
    assert pos_ingressos < cos.find("Feina") < pos_despeses
    assert pos_despeses < cos.find("Transport")

    ingressos_ordenats = ["Altres ingressos", "Beca", "Classes particulars", "Feina"]
    despeses_ordenades = [
        "Altres despeses",
        "Estudis",
        "Menjar",
        "Menjar fora",
        "Oci",
        "Transport",
    ]
    posicions_ingressos = [cos.find(n) for n in ingressos_ordenats]
    posicions_despeses = [cos.find(n) for n in despeses_ordenades]
    assert posicions_ingressos == sorted(posicions_ingressos)
    assert posicions_despeses == sorted(posicions_despeses)
