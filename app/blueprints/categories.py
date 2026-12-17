import sqlite3

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app.db import get_db

bp = Blueprint("categories", __name__, url_prefix="/categories")

PALETA_COLORS = {
    "ingres": ["#2E7D32", "#388E3C", "#43A047", "#66BB6A", "#1B5E20", "#81C784", "#A5D6A7", "#4CAF50"],
    "despesa": ["#D32F2F", "#E53935", "#F44336", "#EF5350", "#C62828", "#B71C1C", "#E57373", "#FF7043"],
}


def _normalitza_nom(nom):
    return " ".join(nom.strip().split())


def _color_per_categoria(db, tipus):
    paleta = PALETA_COLORS.get(tipus, PALETA_COLORS["despesa"])
    total = db.execute(
        "SELECT COUNT(*) FROM categoria WHERE tipus = ?", (tipus,)
    ).fetchone()[0]
    return paleta[total % len(paleta)]


def _obte_categoria_o_404(db, categoria_id):
    categoria = db.execute(
        "SELECT id, nom, tipus, color FROM categoria WHERE id = ?",
        (categoria_id,),
    ).fetchone()
    if categoria is None:
        abort(404)
    return categoria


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


@bp.route("/nova", methods=["GET", "POST"])
def nova():
    valors = {"nom": "", "tipus": "despesa"}
    errors = {}

    if request.method == "POST":
        valors["nom"] = request.form.get("nom", "")
        valors["tipus"] = request.form.get("tipus", "")
        nom = _normalitza_nom(valors["nom"])
        tipus = valors["tipus"]

        if not nom:
            errors["nom"] = "El nom és obligatori"
        elif len(nom) > 30:
            errors["nom"] = "El nom ha de tenir com a màxim 30 caràcters"

        if tipus not in ("ingres", "despesa"):
            errors["tipus"] = "El tipus no és vàlid"

        if not errors:
            db = get_db()
            duplicada = db.execute(
                "SELECT id FROM categoria WHERE casefold(nom) = casefold(?) AND tipus = ?",
                (nom, tipus),
            ).fetchone()
            if duplicada:
                errors["nom"] = "Ja existeix una categoria amb aquest nom"
            else:
                color = _color_per_categoria(db, tipus)
                db.execute(
                    "INSERT INTO categoria (nom, tipus, color) VALUES (?, ?, ?)",
                    (nom, tipus, color),
                )
                db.commit()
                flash("Categoria creada.", "ok")
                return redirect(url_for("categories.index"))

        valors["nom"] = request.form.get("nom", "")
        return render_template(
            "categories/form.html",
            valors=valors,
            errors=errors,
            titol="Nova categoria",
            accio=url_for("categories.nova"),
            mostra_tipus=True,
        ), 400

    return render_template(
        "categories/form.html",
        valors=valors,
        errors={},
        titol="Nova categoria",
        accio=url_for("categories.nova"),
        mostra_tipus=True,
    )


@bp.route("/<int:categoria_id>/editar", methods=["GET", "POST"])
def editar(categoria_id):
    db = get_db()
    categoria = _obte_categoria_o_404(db, categoria_id)
    valors = {"nom": categoria["nom"], "tipus": categoria["tipus"]}
    errors = {}

    if request.method == "POST":
        valors["nom"] = request.form.get("nom", "")
        nom = _normalitza_nom(valors["nom"])

        if not nom:
            errors["nom"] = "El nom és obligatori"
        elif len(nom) > 30:
            errors["nom"] = "El nom ha de tenir com a màxim 30 caràcters"

        if not errors:
            duplicada = db.execute(
                "SELECT id FROM categoria WHERE casefold(nom) = casefold(?) AND tipus = ? AND id != ?",
                (nom, categoria["tipus"], categoria_id),
            ).fetchone()
            if duplicada:
                errors["nom"] = "Ja existeix una categoria amb aquest nom"
            else:
                db.execute(
                    "UPDATE categoria SET nom = ? WHERE id = ?",
                    (nom, categoria_id),
                )
                db.commit()
                flash("Categoria actualitzada.", "ok")
                return redirect(url_for("categories.index"))

        valors["nom"] = request.form.get("nom", "")
        return render_template(
            "categories/form.html",
            valors=valors,
            errors=errors,
            titol="Editar categoria",
            accio=url_for("categories.editar", categoria_id=categoria_id),
            mostra_tipus=False,
        ), 400

    return render_template(
        "categories/form.html",
        valors=valors,
        errors=errors,
        titol="Editar categoria",
        accio=url_for("categories.editar", categoria_id=categoria_id),
        mostra_tipus=False,
    )


@bp.post("/<int:categoria_id>/esborrar")
def esborrar(categoria_id):
    db = get_db()
    categoria = _obte_categoria_o_404(db, categoria_id)
    total_moviments = db.execute(
        "SELECT COUNT(*) FROM moviment WHERE categoria_id = ?",
        (categoria_id,),
    ).fetchone()[0]
    if total_moviments > 0:
        flash(
            f"No es pot esborrar: la categoria té {total_moviments} moviments",
            "error",
        )
        return redirect(url_for("categories.index"))

    db.execute("DELETE FROM categoria WHERE id = ?", (categoria_id,))
    db.commit()
    flash("Categoria esborrada.", "ok")
    return redirect(url_for("categories.index"))
