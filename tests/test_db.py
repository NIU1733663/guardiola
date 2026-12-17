from app.db import get_db, init_db


def test_rnf01_init_db_activa_claus_foranes(app):
    with app.app_context():
        init_db()

        assert get_db().execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_rnf01_get_db_activa_claus_foranes_a_cada_connexio(app):
    with app.app_context():
        assert get_db().execute("PRAGMA foreign_keys").fetchone()[0] == 1
