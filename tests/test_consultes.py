import pytest

from app.consultes import resum_mes
from app.db import get_db, init_db


@pytest.fixture
def db(app):
    with app.app_context():
        init_db()
        yield get_db()


def _moviment(db, nom_categoria, import_centims, data):
    categoria = db.execute(
        "SELECT id, tipus FROM categoria WHERE nom = ?", (nom_categoria,)
    ).fetchone()
    db.execute(
        "INSERT INTO moviment (tipus, import_centims, data, categoria_id) "
        "VALUES (?, ?, ?, ?)",
        (categoria["tipus"], import_centims, data, categoria["id"]),
    )


def test_rf14_calcul_del_resum_del_mes(db):
    _moviment(db, "Feina", 300000, "2026-11-10")
    _moviment(db, "Oci", 4345, "2026-11-30")
    _moviment(db, "Feina", 60000, "2026-12-01")
    _moviment(db, "Beca", 4000, "2026-12-15")
    _moviment(db, "Menjar", 40000, "2026-12-20")
    _moviment(db, "Oci", 1235, "2026-12-31")
    _moviment(db, "Oci", 9999, "2027-01-01")

    assert resum_mes(db, "2026-12") == {
        "ingressos": 64000,
        "despeses": 41235,
        "saldo": 22765,
        "saldo_acumulat": 318420,
    }


def test_rf14_mes_sense_moviments_conserva_el_saldo_acumulat(db):
    _moviment(db, "Oci", 1000, "2026-12-31")

    assert resum_mes(db, "2027-01") == {
        "ingressos": 0,
        "despeses": 0,
        "saldo": 0,
        "saldo_acumulat": -1000,
    }
