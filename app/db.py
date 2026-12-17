import sqlite3

import click
from flask import current_app, g
from flask.cli import with_appcontext


CATEGORIES_PREDETERMINADES = [
    ("Feina", "ingres", "#2E7D32"),
    ("Beca", "ingres", "#388E3C"),
    ("Classes particulars", "ingres", "#43A047"),
    ("Altres ingressos", "ingres", "#66BB6A"),
    ("Menjar", "despesa", "#257DE0"),
    ("Transport", "despesa", "#F47230"),
    ("Oci", "despesa", "#00B894"),
    ("Menjar fora", "despesa", "#F2A600"),
    ("Estudis", "despesa", "#EE7FAC"),
    ("Altres despeses", "despesa", "#008A17"),
]


def _casefold(text):
    if text is None:
        return None
    return str(text).casefold()


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.create_function("casefold", 1, _casefold)
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def inserir_categories_predeterminades(db):
    total = db.execute("SELECT COUNT(*) FROM categoria").fetchone()[0]
    if total:
        return
    db.executemany(
        "INSERT INTO categoria (nom, tipus, color) VALUES (?, ?, ?)",
        CATEGORIES_PREDETERMINADES,
    )


def init_db():
    db = get_db()
    try:
        with current_app.open_resource("schema.sql") as f:
            db.executescript(f.read().decode("utf8"))
    except FileNotFoundError:
        return
    inserir_categories_predeterminades(db)
    db.commit()


@click.command("init-db")
@with_appcontext
def init_db_command():
    init_db()
    click.echo("Base de dades inicialitzada.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
