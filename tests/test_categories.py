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


def test_rf02_crear_una_categoria_nova(client, app):
    with app.app_context():
        init_db()

    resposta = client.post(
        "/categories/nova",
        data={"nom": "Gimnàs", "tipus": "despesa"},
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert "Gimnàs" in cos
    pos_despeses = cos.find("Despeses")
    assert pos_despeses < cos.find("Gimnàs")

    with app.app_context():
        categoria = get_db().execute(
            "SELECT nom, tipus, color FROM categoria WHERE nom = ?", ("Gimnàs",)
        ).fetchone()
        assert categoria is not None
        assert categoria["tipus"] == "despesa"
        assert categoria["color"].startswith("#") and len(categoria["color"]) == 7


def test_rf02_rebutjar_una_categoria_amb_nom_buit(client, app):
    with app.app_context():
        init_db()
        abans = get_db().execute("SELECT COUNT(*) FROM categoria").fetchone()[0]

    resposta = client.post(
        "/categories/nova",
        data={"nom": "", "tipus": "despesa"},
    )

    assert resposta.status_code == 400
    cos = resposta.get_data(as_text=True)
    assert "El nom és obligatori" in cos

    with app.app_context():
        despres = get_db().execute("SELECT COUNT(*) FROM categoria").fetchone()[0]
        assert despres == abans


def test_rf04_rebutjar_un_nom_de_categoria_duplicat(client, app):
    with app.app_context():
        init_db()
        abans = get_db().execute(
            "SELECT COUNT(*) FROM categoria WHERE tipus = 'despesa'"
        ).fetchone()[0]

    resposta = client.post(
        "/categories/nova",
        data={"nom": "transport", "tipus": "despesa"},
    )

    assert resposta.status_code == 400
    cos = resposta.get_data(as_text=True)
    assert "Ja existeix una categoria amb aquest nom" in cos

    with app.app_context():
        despres = get_db().execute(
            "SELECT COUNT(*) FROM categoria WHERE tipus = 'despesa'"
        ).fetchone()[0]
        assert despres == abans


def test_rf04_rebutjar_duplicat_amb_accents_en_crear(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        db.execute(
            "INSERT INTO categoria (nom, tipus, color) VALUES (?, ?, ?)",
            ("Gimnàs", "despesa", "#AABBCC"),
        )
        db.commit()
        abans = db.execute(
            "SELECT COUNT(*) FROM categoria WHERE tipus = 'despesa'"
        ).fetchone()[0]

    resposta = client.post(
        "/categories/nova",
        data={"nom": "GIMNÀS", "tipus": "despesa"},
    )

    assert resposta.status_code == 400
    cos = resposta.get_data(as_text=True)
    assert "Ja existeix una categoria amb aquest nom" in cos

    with app.app_context():
        despres = get_db().execute(
            "SELECT COUNT(*) FROM categoria WHERE tipus = 'despesa'"
        ).fetchone()[0]
        assert despres == abans


def test_rf03_reanomenar_una_categoria(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        categoria = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Oci", "despesa"),
        ).fetchone()
        categoria_id = categoria["id"]
        db.execute(
            "INSERT INTO moviment (tipus, import_centims, data, categoria_id, descripcio, creat_el) "
            "VALUES ('despesa', 1250, '2026-12-02', ?, 'Cinema', '2026-12-02 10:00:00')",
            (categoria_id,),
        )
        db.commit()

    resposta = client.post(
        f"/categories/{categoria_id}/editar",
        data={"nom": "Oci i cultura"},
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert "Oci i cultura" in cos
    assert "Oci</li>" not in cos.replace("Oci i cultura", "")

    with app.app_context():
        db = get_db()
        antiga = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Oci", "despesa"),
        ).fetchone()
        nova = db.execute(
            "SELECT id, tipus FROM categoria WHERE nom = ? AND tipus = ?",
            ("Oci i cultura", "despesa"),
        ).fetchone()
        moviment = db.execute(
            "SELECT categoria_id FROM moviment WHERE descripcio = ?",
            ("Cinema",),
        ).fetchone()
        assert antiga is None
        assert nova is not None
        assert nova["tipus"] == "despesa"
        assert moviment["categoria_id"] == nova["id"]


def test_rf04_rebutjar_duplicat_en_renomenar(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        categoria = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Oci", "despesa"),
        ).fetchone()
        categoria_id = categoria["id"]

    resposta = client.post(
        f"/categories/{categoria_id}/editar",
        data={"nom": "transport"},
    )

    assert resposta.status_code == 400
    cos = resposta.get_data(as_text=True)
    assert "Ja existeix una categoria amb aquest nom" in cos

    with app.app_context():
        db = get_db()
        actual = db.execute(
            "SELECT nom FROM categoria WHERE id = ?",
            (categoria_id,),
        ).fetchone()
        assert actual["nom"] == "Oci"


def test_rf04_rebutjar_duplicat_amb_accents_en_renomenar(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        db.execute(
            "INSERT INTO categoria (nom, tipus, color) VALUES (?, ?, ?)",
            ("Gimnàs", "despesa", "#AABBCC"),
        )
        db.commit()
        categoria_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Oci", "despesa"),
        ).fetchone()["id"]

    resposta = client.post(
        f"/categories/{categoria_id}/editar",
        data={"nom": "GIMNÀS"},
    )

    assert resposta.status_code == 400
    cos = resposta.get_data(as_text=True)
    assert "Ja existeix una categoria amb aquest nom" in cos

    with app.app_context():
        actual = get_db().execute(
            "SELECT nom FROM categoria WHERE id = ?",
            (categoria_id,),
        ).fetchone()
        assert actual["nom"] == "Oci"


def test_rf03_renomenar_categoria_inexistent_retorna_404(client, app):
    with app.app_context():
        init_db()

    resposta = client.get("/categories/9999/editar")
    assert resposta.status_code == 404


def test_rf05_esborrar_una_categoria_sense_moviments(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        db.execute(
            "INSERT INTO categoria (nom, tipus, color) VALUES (?, ?, ?)",
            ("Gimnàs", "despesa", "#AABBCC"),
        )
        db.commit()
        categoria_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Gimnàs", "despesa"),
        ).fetchone()["id"]

    resposta = client.post(
        f"/categories/{categoria_id}/esborrar",
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert "Gimnàs" not in cos

    with app.app_context():
        categoria = get_db().execute(
            "SELECT id FROM categoria WHERE id = ?",
            (categoria_id,),
        ).fetchone()
        assert categoria is None


def test_rf05_no_es_pot_esborrar_una_categoria_amb_moviments(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        categoria_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Transport", "despesa"),
        ).fetchone()["id"]
        for i in range(3):
            db.execute(
                "INSERT INTO moviment (tipus, import_centims, data, categoria_id, descripcio, creat_el) "
                "VALUES ('despesa', 1000, ?, ?, ?, '2026-12-01 10:00:00')",
                (f"2026-12-0{i + 1}", categoria_id, f"Moviment {i + 1}"),
            )
        db.commit()

    resposta = client.post(
        f"/categories/{categoria_id}/esborrar",
        follow_redirects=True,
    )

    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert "No es pot esborrar: la categoria té 3 moviments" in cos
    assert "Transport" in cos

    with app.app_context():
        db = get_db()
        categoria = db.execute(
            "SELECT id, nom FROM categoria WHERE id = ?",
            (categoria_id,),
        ).fetchone()
        assert categoria is not None
        assert categoria["nom"] == "Transport"
