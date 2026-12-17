import sqlite3
from datetime import date
from pathlib import Path

import pytest

from app.db import get_db, init_db


def _insertar_moviment(db, categoria_id, tipus, data, descripcio, import_centims=1000):
    db.execute(
        "INSERT INTO moviment "
        "(tipus, import_centims, data, categoria_id, descripcio) "
        "VALUES (?, ?, ?, ?, ?)",
        (tipus, import_centims, data, categoria_id, descripcio),
    )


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


def test_rf10_llistat_ordenat_per_data_descendent(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        categoria_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Transport", "despesa"),
        ).fetchone()["id"]
        _insertar_moviment(db, categoria_id, "despesa", "2026-11-27", "Cinema")
        _insertar_moviment(db, categoria_id, "despesa", "2026-12-02", "Abonament")
        _insertar_moviment(db, categoria_id, "despesa", "2026-11-29", "Llibres")
        db.commit()

    resposta = client.get("/moviments")
    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    posicions = [cos.find(d) for d in ("02/12/2026", "29/11/2026", "27/11/2026")]
    assert all(posicio >= 0 for posicio in posicions)
    assert posicions == sorted(posicions)


def test_rf10_igualtat_de_data_ordenat_per_id_descendent(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        categoria_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Transport", "despesa"),
        ).fetchone()["id"]
        _insertar_moviment(db, categoria_id, "despesa", "2026-12-02", "Primer")
        _insertar_moviment(db, categoria_id, "despesa", "2026-12-02", "Segon")
        db.commit()

    resposta = client.get("/moviments")
    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert cos.find("Segon") < cos.find("Primer")


def test_rf10_ingres_en_verd_amb_mes_i_despesa_en_vermell_amb_menos(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        ingressos_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Feina", "ingres"),
        ).fetchone()["id"]
        despeses_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ? AND tipus = ?",
            ("Transport", "despesa"),
        ).fetchone()["id"]
        _insertar_moviment(db, ingressos_id, "ingres", "2026-12-01", "Nòmina", 1000)
        _insertar_moviment(db, despeses_id, "despesa", "2026-12-02", "Bitllet", 500)
        db.commit()

    resposta = client.get("/moviments")
    assert resposta.status_code == 200
    cos = resposta.get_data(as_text=True)
    assert 'class="import import-ingres">+10,00 €' in cos
    assert 'class="import import-despesa">-5,00 €' in cos

    css = (Path(app.root_path) / "static" / "css" / "style.css").read_text()
    assert ".import-ingres { color: var(--ok); }" in css
    assert ".import-despesa { color: var(--error); }" in css


def _id_categoria(db, nom):
    return db.execute(
        "SELECT id FROM categoria WHERE nom = ?", (nom,)
    ).fetchone()["id"]


def _files_del_llistat(resposta):
    assert resposta.status_code == 200
    return resposta.get_data(as_text=True).count('class="import import-')


def _preparar_moviments_per_filtrar(app):
    with app.app_context():
        init_db()
        db = get_db()
        transport = _id_categoria(db, "Transport")
        oci = _id_categoria(db, "Oci")
        _insertar_moviment(db, transport, "despesa", "2026-12-01", "Bus")
        _insertar_moviment(db, transport, "despesa", "2026-12-31", "Tren")
        for dia in ("02", "03", "04"):
            _insertar_moviment(db, oci, "despesa", f"2026-12-{dia}", "Cinema")
        _insertar_moviment(db, transport, "despesa", "2026-11-30", "Metro")
        db.commit()
    return transport


def test_rf11_filtrar_per_mes_i_categoria(client, app):
    transport = _preparar_moviments_per_filtrar(app)

    resposta = client.get(f"/moviments?mes=2026-12&categoria={transport}")

    assert _files_del_llistat(resposta) == 2
    cos = resposta.get_data(as_text=True)
    assert 'value="2026-12"' in cos
    assert f'<option value="{transport}" selected>' in cos


def test_rf11_filtrar_nomes_per_mes_o_nomes_per_categoria(client, app):
    transport = _preparar_moviments_per_filtrar(app)

    assert _files_del_llistat(client.get("/moviments?mes=2026-12")) == 5
    assert _files_del_llistat(client.get(f"/moviments?categoria={transport}")) == 3
    assert _files_del_llistat(client.get("/moviments?mes=&categoria=")) == 6


def test_rf11_mes_invalid_s_ignora_amb_avis(client, app):
    _preparar_moviments_per_filtrar(app)

    resposta = client.get("/moviments?mes=2026-13")

    assert _files_del_llistat(resposta) == 6
    assert "Mes no vàlid" in resposta.get_data(as_text=True)


def test_rf12_cercar_per_descripcio_sense_distingir_majuscules(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        transport = _id_categoria(db, "Transport")
        _insertar_moviment(db, transport, "despesa", "2026-12-02", "Abonament T-Jove")
        _insertar_moviment(db, transport, "despesa", "2026-12-03", "CAFÈ 100%")
        _insertar_moviment(db, transport, "despesa", "2026-12-04", None)
        db.commit()

    resposta = client.get("/moviments?q=t-jove")
    assert _files_del_llistat(resposta) == 1
    assert "Abonament T-Jove" in resposta.get_data(as_text=True)

    assert _files_del_llistat(client.get("/moviments?q=cafè")) == 1
    assert _files_del_llistat(client.get("/moviments", query_string={"q": "%"})) == 1
    assert _files_del_llistat(client.get("/moviments?q=inexistent")) == 0


def test_rf12_cerca_combinable_amb_els_filtres(client, app):
    transport = _preparar_moviments_per_filtrar(app)

    url = f"/moviments?mes=2026-12&categoria={transport}&q=TREN"
    resposta = client.get(url)

    assert _files_del_llistat(resposta) == 1
    assert 'value="TREN"' in resposta.get_data(as_text=True)
    assert _files_del_llistat(client.get("/moviments?mes=2026-11&q=tren")) == 0


def _preparar_25_moviments(app):
    with app.app_context():
        init_db()
        db = get_db()
        transport = _id_categoria(db, "Transport")
        for dia in range(1, 26):
            _insertar_moviment(
                db, transport, "despesa", f"2026-12-{dia:02d}", f"Bus {dia}"
            )
        db.commit()


def test_rf13_paginacio_del_llistat(client, app):
    _preparar_25_moviments(app)

    primera = client.get("/moviments?pagina=1")
    assert _files_del_llistat(primera) == 20
    assert "Següent" in primera.get_data(as_text=True)
    assert "Anterior" not in primera.get_data(as_text=True)

    segona = client.get("/moviments?pagina=2")
    assert _files_del_llistat(segona) == 5
    assert "Anterior" in segona.get_data(as_text=True)
    assert "Següent" not in segona.get_data(as_text=True)


def test_rf13_els_enllacos_conserven_els_filtres(client, app):
    _preparar_25_moviments(app)

    cos = client.get("/moviments?mes=2026-12&q=bus").get_data(as_text=True)

    enllac = cos.split('rel="next" href="')[1].split('"')[0].replace("&amp;", "&")
    assert "mes=2026-12" in enllac
    assert "q=bus" in enllac
    assert _files_del_llistat(client.get(enllac)) == 5


@pytest.mark.parametrize(
    "pagina,esperats", [("0", 20), ("abc", 20), ("-1", 20), ("99", 5)]
)
def test_rf13_pagina_fora_de_rang(client, app, pagina, esperats):
    _preparar_25_moviments(app)

    assert _files_del_llistat(client.get(f"/moviments?pagina={pagina}")) == esperats


def _crear_sopar(app):
    """Crea la despesa "Sopar amb amics" de 24,80 € i retorna (id, categoria)."""
    with app.app_context():
        init_db()
        db = get_db()
        oci = _id_categoria(db, "Oci")
        _insertar_moviment(
            db, oci, "despesa", "2026-12-05", "Sopar amb amics", 2480
        )
        db.commit()
        return db.execute("SELECT id FROM moviment").fetchone()["id"], oci


def _formulari_sopar(categoria_id, **canvis):
    return {
        "tipus": "despesa",
        "import": "24,80",
        "data": "05/12/2026",
        "categoria": str(categoria_id),
        "descripcio": "Sopar amb amics",
        **canvis,
    }


def test_rf08_modificar_l_import_d_un_moviment(client, app):
    moviment_id, oci = _crear_sopar(app)

    formulari = client.get(f"/moviments/{moviment_id}/editar")
    assert formulari.status_code == 200
    cos = formulari.get_data(as_text=True)
    assert 'value="24,80"' in cos
    assert 'value="05/12/2026"' in cos
    assert f'<option value="{oci}" selected>' in cos

    resposta = client.post(
        f"/moviments/{moviment_id}/editar",
        data=_formulari_sopar(oci, **{"import": "20,00"}),
        follow_redirects=True,
    )

    assert _files_del_llistat(resposta) == 1
    cos = resposta.get_data(as_text=True)
    assert "Sopar amb amics" in cos
    assert "-20,00 €" in cos


def test_rf08_modificar_tots_els_camps(client, app):
    moviment_id, _ = _crear_sopar(app)
    with app.app_context():
        feina = _id_categoria(get_db(), "Feina")

    client.post(
        f"/moviments/{moviment_id}/editar",
        data={
            "tipus": "ingres",
            "import": "1.200,00",
            "data": "01/11/2026",
            "categoria": str(feina),
            "descripcio": "",
        },
    )

    with app.app_context():
        moviment = get_db().execute(
            "SELECT tipus, import_centims, data, categoria_id, descripcio "
            "FROM moviment WHERE id = ?",
            (moviment_id,),
        ).fetchone()
    assert tuple(moviment) == ("ingres", 120000, "2026-11-01", feina, None)


def test_rf08_la_modificacio_tambe_es_valida(client, app):
    moviment_id, oci = _crear_sopar(app)

    resposta = client.post(
        f"/moviments/{moviment_id}/editar",
        data=_formulari_sopar(oci, **{"import": "0"}),
    )

    assert resposta.status_code == 400
    cos = resposta.get_data(as_text=True).replace("&#39;", "'")
    assert "L'import ha de ser més gran que 0" in cos
    assert "-24,80 €" in client.get("/moviments").get_data(as_text=True)


def test_rf08_editar_moviment_inexistent_retorna_404(client, app):
    _, oci = _crear_sopar(app)

    assert client.get("/moviments/9999/editar").status_code == 404
    resposta = client.post("/moviments/9999/editar", data=_formulari_sopar(oci))
    assert resposta.status_code == 404


def test_rf09_esborrar_un_moviment_amb_confirmacio(client, app):
    with app.app_context():
        init_db()
        db = get_db()
        _insertar_moviment(
            db, _id_categoria(db, "Oci"), "despesa", "2026-12-05", "Cinema"
        )
        db.commit()
        moviment_id = db.execute("SELECT id FROM moviment").fetchone()["id"]

    cos = client.get("/moviments").get_data(as_text=True)
    assert "Cinema" in cos
    assert f'action="/moviments/{moviment_id}/esborrar"' in cos
    assert 'onsubmit="return confirm(' in cos

    resposta = client.post(
        f"/moviments/{moviment_id}/esborrar", follow_redirects=True
    )

    assert resposta.status_code == 200
    assert "Cinema" not in resposta.get_data(as_text=True)


def test_rf09_esborrar_nomes_per_post_i_404_si_no_existeix(client, app):
    with app.app_context():
        init_db()

    assert client.get("/moviments/1/esborrar").status_code == 405
    assert client.post("/moviments/1/esborrar").status_code == 404
