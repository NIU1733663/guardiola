import sqlite3

from flask import Blueprint, render_template

from app.db import get_db

bp = Blueprint("categories", __name__, url_prefix="/categories")


@bp.get("")
def index():
    db = get_db()
    try:
        categories = db.execute(
            "SELECT id, nom, tipus, color FROM categoria ORDER BY nom COLLATE NOCASE ASC"
        ).fetchall()
    except sqlite3.OperationalError:
        categories = []
    ingressos = [c for c in categories if c["tipus"] == "ingres"]
    despeses = [c for c in categories if c["tipus"] == "despesa"]
    return render_template(
        "categories/index.html", ingressos=ingressos, despeses=despeses
    )
