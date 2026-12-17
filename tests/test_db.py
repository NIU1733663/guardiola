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
            ("Transport", "despesa", "#336699"),
        )
        categoria_id = db.execute(
            "SELECT id FROM categoria WHERE nom = ?", ("Transport",)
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
