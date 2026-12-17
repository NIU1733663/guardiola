import pytest

from app.consultes import pressupostos_mes, resum_mes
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


def _pressupost(db, nom_categoria, mes, limit_centims):
    db.execute(
        "INSERT INTO pressupost (categoria_id, mes, limit_centims) "
        "SELECT id, ?, ? FROM categoria WHERE nom = ?",
        (mes, limit_centims, nom_categoria),
    )


@pytest.mark.parametrize(
    "gastat,percentatge,estat",
    [
        (5000, 50, "ok"),
        (7999, 79, "ok"),
        (8000, 80, "avis"),
        (9500, 95, "avis"),
        (9999, 99, "avis"),
        (10000, 100, "superat"),
        (13000, 130, "superat"),
    ],
)
def test_rf17_estat_del_pressupost(db, gastat, percentatge, estat):
    _pressupost(db, "Oci", "2026-12", 10000)
    _moviment(db, "Oci", 1000, "2026-12-01")
    _moviment(db, "Oci", gastat - 1000, "2026-12-31")
    _moviment(db, "Oci", 5000, "2026-11-30")
    _moviment(db, "Menjar", 5000, "2026-12-10")

    (pressupost,) = pressupostos_mes(db, "2026-12")

    assert pressupost["categoria"] == "Oci"
    assert pressupost["gastat"] == gastat
    assert pressupost["limit"] == 10000
    assert pressupost["percentatge"] == percentatge
    assert pressupost["estat"] == estat


def test_rf17_pressupost_sense_despeses(db):
    _pressupost(db, "Oci", "2026-12", 10000)

    (pressupost,) = pressupostos_mes(db, "2026-12")

    assert (pressupost["gastat"], pressupost["percentatge"]) == (0, 0)
    assert pressupostos_mes(db, "2027-01") == []
