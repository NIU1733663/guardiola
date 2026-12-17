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
