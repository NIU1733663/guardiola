from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.db import get_db
from app.format import centims_a_text, es_mes_valid, text_a_centims

bp = Blueprint("pressupostos", __name__, url_prefix="/pressupostos")


def _categoria_del_formulari(db):
    return db.execute(
        "SELECT id, tipus FROM categoria WHERE id = ?",
        (request.form.get("categoria", ""),),
    ).fetchone()


def _valida_pressupost(categoria, limit_text):
    errors = {}
    limit_centims = None
    if categoria is None:
        errors["categoria"] = "La categoria no existeix"
    elif categoria["tipus"] != "despesa":
        errors["categoria"] = "Només es poden pressupostar categories de despesa"
    try:
        limit_centims = text_a_centims(limit_text)
    except ValueError as error:
        errors["limit"] = str(error)
    return limit_centims, errors


def _desa_pressupost(db, categoria_id, mes, limit_centims):
    db.execute(
        "INSERT INTO pressupost (categoria_id, mes, limit_centims) VALUES (?, ?, ?) "
        "ON CONFLICT (categoria_id, mes) "
        "DO UPDATE SET limit_centims = excluded.limit_centims",
        (categoria_id, mes, limit_centims),
    )
    db.commit()


def _elimina_pressupost(db, categoria_id, mes):
    db.execute(
        "DELETE FROM pressupost WHERE categoria_id = ? AND mes = ?",
        (categoria_id, mes),
    )
    db.commit()


def _pressupostos_del_mes(db, mes):
    return db.execute(
        "SELECT p.categoria_id, c.nom AS categoria, p.limit_centims "
        "FROM pressupost p JOIN categoria c ON c.id = p.categoria_id "
        "WHERE p.mes = ? ORDER BY casefold(c.nom)",
        (mes,),
    ).fetchall()


def _mostra_pagina(db, mes, valors=None, errors=None):
    categories = db.execute(
        "SELECT id, nom FROM categoria WHERE tipus = 'despesa' ORDER BY casefold(nom)"
    ).fetchall()
    html = render_template(
        "pressupostos/index.html",
        mes=mes,
        categories=categories,
        pressupostos=_pressupostos_del_mes(db, mes),
        valors=valors or {"categoria": "", "limit": ""},
        errors=errors or {},
    )
    return html, 400 if errors else 200


@bp.route("", methods=["GET", "POST"])
def index():
    mes = request.args.get("mes") or date.today().strftime("%Y-%m")
    if not es_mes_valid(mes):
        flash("Mes no vàlid", "error")
        return redirect(url_for("pressupostos.index"))

    db = get_db()
    if request.method == "GET":
        return _mostra_pagina(db, mes)

    if request.form.get("accio") == "eliminar":
        _elimina_pressupost(db, request.form.get("categoria", ""), mes)
        flash("Pressupost eliminat.", "ok")
        return redirect(url_for("pressupostos.index", mes=mes))

    categoria = _categoria_del_formulari(db)
    limit_text = request.form.get("limit", "")
    limit_centims, errors = _valida_pressupost(categoria, limit_text)
    if errors:
        valors = {"categoria": request.form.get("categoria", ""), "limit": limit_text}
        return _mostra_pagina(db, mes, valors, errors)

    _desa_pressupost(db, categoria["id"], mes, limit_centims)
    flash(f"Pressupost desat: {centims_a_text(limit_centims)}.", "ok")
    return redirect(url_for("pressupostos.index", mes=mes))
