import sqlite3
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.db import get_db
from app.format import data_a_iso, iso_a_data, text_a_centims

bp = Blueprint("moviments", __name__, url_prefix="/moviments")


def _categories_agrupades(db):
    categories = db.execute(
        "SELECT id, nom, tipus FROM categoria ORDER BY nom COLLATE NOCASE ASC"
    ).fetchall()
    return {
        "ingres": [c for c in categories if c["tipus"] == "ingres"],
        "despesa": [c for c in categories if c["tipus"] == "despesa"],
    }


@bp.get("")
def index():
    db = get_db()
    try:
        files = db.execute(
            "SELECT m.tipus, m.data, m.descripcio, "
            "CASE WHEN m.tipus = 'despesa' THEN -m.import_centims "
            "ELSE m.import_centims END AS import_centims, "
            "c.nom AS categoria_nom "
            "FROM moviment m JOIN categoria c ON c.id = m.categoria_id"
        ).fetchall()
    except sqlite3.OperationalError:
        files = []

    moviments = [
        {
            "data": iso_a_data(row["data"]),
            "tipus": row["tipus"],
            "categoria": row["categoria_nom"],
            "descripcio": row["descripcio"] or "",
            "import_centims": row["import_centims"],
        }
        for row in files
    ]
    return render_template("moviments/index.html", moviments=moviments)


@bp.route("/nou", methods=["GET", "POST"])
def nou():
    db = get_db()
    categories = _categories_agrupades(db)

    if request.method == "POST":
        tipus = request.form.get("tipus", "despesa")
        import_text = request.form.get("import", "")
        data_text = request.form.get("data", "")
        categoria_id = request.form.get("categoria", "")
        descripcio = request.form.get("descripcio", "").strip()

        import_centims = text_a_centims(import_text)
        data_iso = data_a_iso(data_text)

        db.execute(
            "INSERT INTO moviment "
            "(tipus, import_centims, data, categoria_id, descripcio) "
            "VALUES (?, ?, ?, ?, ?)",
            (tipus, import_centims, data_iso, categoria_id, descripcio or None),
        )
        db.commit()
        flash("Moviment creat.", "ok")
        return redirect(url_for("moviments.index"))

    valors = {
        "tipus": "despesa",
        "import": "",
        "data": date.today().strftime("%d/%m/%Y"),
        "categoria": "",
        "descripcio": "",
    }
    return render_template(
        "moviments/form.html",
        valors=valors,
        errors={},
        categories=categories,
        titol="Nou moviment",
        accio=url_for("moviments.nou"),
    )
