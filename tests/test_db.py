import sqlite3

import pytest

from app.db import get_db, init_db


def test_rnf01_init_db_activa_claus_foranes(app):
    with app.app_context():
        init_db()

        assert get_db().execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_rnf01_get_db_activa_claus_foranes_a_cada_connexio(app):
    with app.app_context():
        assert get_db().execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_rnf01_schema_import_zero_es_rebutja(app):
    with app.app_context():
        init_db()
        db = get_db()
        db.execute(
            "INSERT INTO categoria (nom, tipus, color) VALUES (?, ?, ?)",
            ("Prova", "despesa", "#336699"),
        )
        categoria_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ?", ("Prova",)
        ).fetchone()["id"]

        with pytest.raises(sqlite3.IntegrityError):
            db.execute(
                """INSERT INTO moviment
                   (tipus, import_centims, data, categoria_id, descripcio)
                   VALUES (?, ?, ?, ?, ?)""",
                ("despesa", 0, "2026-12-02", categoria_id, "Abonament T-Jove"),
            )


def test_rnf01_schema_categoria_inexistent_es_rebutja(app):
    with app.app_context():
        init_db()
        db = get_db()

        with pytest.raises(sqlite3.IntegrityError):
            db.execute(
                """INSERT INTO moviment
                   (tipus, import_centims, data, categoria_id, descripcio)
                   VALUES (?, ?, ?, ?, ?)""",
                ("despesa", 1250, "2026-12-02", 999, "Abonament T-Jove"),
            )


def test_rnf01_schema_index_moviment_data_existeix(app):
    with app.app_context():
        init_db()
        indexos = get_db().execute("PRAGMA index_list(moviment)").fetchall()

        assert any(index["name"] == "idx_moviment_data" for index in indexos)


def _id_oci(db):
    return db.execute(
        "SELECT id FROM categoria WHERE nom = ?", ("Oci",)
    ).fetchone()["id"]


def _inserir_pressupost(db, categoria_id, limit_centims=10000):
    db.execute(
        "INSERT INTO pressupost (categoria_id, mes, limit_centims) VALUES (?, ?, ?)",
        (categoria_id, "2026-12", limit_centims),
    )


def test_rnf01_schema_pressupost_duplicat_es_rebutja(app):
    with app.app_context():
        init_db()
        db = get_db()
        _inserir_pressupost(db, _id_oci(db))

        with pytest.raises(sqlite3.IntegrityError):
            _inserir_pressupost(db, _id_oci(db), 12000)


def test_rnf01_schema_esborrar_en_cascada(app):
    with app.app_context():
        init_db()
        db = get_db()
        _inserir_pressupost(db, _id_oci(db))
        db.execute(
            "INSERT INTO objectiu_estalvi (nom, import_objectiu_centims) "
            "VALUES (?, ?)",
            ("Viatge a Roma", 30000),
        )
        db.execute(
            "INSERT INTO aportacio (objectiu_id, import_centims, data) "
            "VALUES (1, 5000, '2026-12-10')"
        )

        db.execute("DELETE FROM categoria WHERE nom = ?", ("Oci",))
        db.execute("DELETE FROM objectiu_estalvi")

        assert db.execute("SELECT COUNT(*) FROM pressupost").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM aportacio").fetchone()[0] == 0


def test_rnf01_ampliar_l_esquema_conserva_les_dades(app):
    with app.app_context():
        init_db()
        db = get_db()
        for taula in ("pressupost", "aportacio", "objectiu_estalvi"):
            db.execute(f"DROP TABLE {taula}")
        db.execute(
            "INSERT INTO moviment (tipus, import_centims, data, categoria_id) "
            "VALUES ('despesa', 1250, '2026-12-02', ?)",
            (_id_oci(db),),
        )
        db.commit()

        init_db()

        assert db.execute("SELECT COUNT(*) FROM moviment").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM pressupost").fetchone()[0] == 0
