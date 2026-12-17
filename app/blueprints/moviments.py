from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app.db import get_db
from app.format import (
    centims_a_text,
    data_a_iso,
    es_mes_valid,
    iso_a_data,
    text_a_centims,
)

bp = Blueprint("moviments", __name__, url_prefix="/moviments")

MOVIMENTS_PER_PAGINA = 20


def categories_agrupades(db):
    categories = db.execute(
        "SELECT id, nom, tipus FROM categoria ORDER BY nom COLLATE NOCASE ASC"
    ).fetchall()
    return {
        "ingres": [c for c in categories if c["tipus"] == "ingres"],
        "despesa": [c for c in categories if c["tipus"] == "despesa"],
    }


def _enter_o_none(text):
    """Converteix un identificador de la URL; None si no és un id possible."""
    if text.isascii() and text.isdigit() and len(text) <= 18:
        return int(text)
    return None


def _filtres_de_la_url():
    mes = request.args.get("mes", "").strip()
    if mes and not es_mes_valid(mes):
        flash("Mes no vàlid", "error")
        mes = ""
    return {
        "mes": mes,
        "categoria": _enter_o_none(request.args.get("categoria", "").strip()),
        "q": request.args.get("q", "").strip(),
    }


def _condicions(filtres):
    """Retorna el WHERE (només fragments fixos) i els seus paràmetres."""
    condicions = []
    parametres = []
    if filtres["mes"]:
        condicions.append("m.data BETWEEN ? AND ?")
        parametres += [f"{filtres['mes']}-01", f"{filtres['mes']}-31"]
    if filtres["categoria"] is not None:
        condicions.append("m.categoria_id = ?")
        parametres.append(filtres["categoria"])
    if filtres["q"]:
        condicions.append("instr(casefold(m.descripcio), casefold(?)) > 0")
        parametres.append(filtres["q"])
    where = "WHERE " + " AND ".join(condicions) + " " if condicions else ""
    return where, parametres


def _total_pagines(db, filtres):
    where, parametres = _condicions(filtres)
    total = db.execute(
        "SELECT COUNT(*) FROM moviment m " + where, parametres
    ).fetchone()[0]
    return max(1, -(-total // MOVIMENTS_PER_PAGINA))


def _cerca_moviments(db, filtres, pagina=1, per_pagina=MOVIMENTS_PER_PAGINA):
    where, parametres = _condicions(filtres)
    files = db.execute(
        "SELECT m.id, m.tipus, m.data, m.descripcio, "
        "CASE WHEN m.tipus = 'despesa' THEN -m.import_centims "
        "ELSE m.import_centims END AS import_centims, "
        "c.nom AS categoria_nom "
        "FROM moviment m JOIN categoria c ON c.id = m.categoria_id "
        + where
        + "ORDER BY m.data DESC, m.id DESC LIMIT ? OFFSET ?",
        parametres + [per_pagina, (pagina - 1) * per_pagina],
    ).fetchall()
    return [
        {
            "id": row["id"],
            "data": iso_a_data(row["data"]),
            "tipus": row["tipus"],
            "categoria": row["categoria_nom"],
            "descripcio": row["descripcio"] or "",
            "import_centims": row["import_centims"],
        }
        for row in files
    ]


def ultims_moviments(db, mes, quantitat=5):
    filtres = {"mes": mes, "categoria": None, "q": ""}
    return _cerca_moviments(db, filtres, per_pagina=quantitat)


def valors_inicials():
    return {
        "tipus": "despesa",
        "import": "",
        "data": date.today().strftime("%d/%m/%Y"),
        "categoria": "",
        "descripcio": "",
    }


def _url_de_tornada(data):
    """Dashboard del mes del moviment si l'acció ve d'allà; si no, el llistat."""
    if request.args.get("torna") == "dashboard":
        return url_for("dashboard.index", mes=data[:7])
    return url_for("moviments.index")


@bp.get("")
def index():
    db = get_db()
    filtres = _filtres_de_la_url()
    total_pagines = _total_pagines(db, filtres)
    pagina = _enter_o_none(request.args.get("pagina", "")) or 1
    pagina = min(pagina, total_pagines)
    return render_template(
        "moviments/index.html",
        moviments=_cerca_moviments(db, filtres, pagina),
        categories=categories_agrupades(db),
        filtres=filtres,
        mes=filtres["mes"],
        filtres_url={clau: valor for clau, valor in filtres.items() if valor},
        pagina=pagina,
        total_pagines=total_pagines,
    )


def _valors_del_formulari():
    return {
        "tipus": request.form.get("tipus", "despesa"),
        "import": request.form.get("import", ""),
        "data": request.form.get("data", ""),
        "categoria": request.form.get("categoria", ""),
        "descripcio": request.form.get("descripcio", "").strip(),
    }


def _error_de_categoria(db, categoria_id, tipus):
    categoria = db.execute(
        "SELECT tipus FROM categoria WHERE id = ?", (categoria_id,)
    ).fetchone()
    if categoria is None:
        return "La categoria no existeix"
    if categoria["tipus"] != tipus:
        return "El tipus no coincideix amb la categoria"
    return None


def _valida_moviment(db, valors):
    """Valida el formulari (RF-07). Retorna les dades a desar i els errors."""
    dades = {"tipus": valors["tipus"], "descripcio": valors["descripcio"] or None}
    errors = {}

    try:
        dades["import_centims"] = text_a_centims(valors["import"])
    except ValueError as error:
        errors["import"] = str(error)

    try:
        dades["data"] = data_a_iso(valors["data"])
    except ValueError as error:
        errors["data"] = str(error)

    dades["categoria_id"] = _enter_o_none(valors["categoria"])
    error_categoria = _error_de_categoria(db, dades["categoria_id"], valors["tipus"])
    if error_categoria:
        errors["categoria"] = error_categoria

    if len(valors["descripcio"]) > 100:
        errors["descripcio"] = "La descripció no pot superar 100 caràcters"

    return dades, errors


def _mostra_formulari(db, titol, valors, errors=None):
    html = render_template(
        "moviments/form.html",
        titol=titol,
        valors=valors,
        errors=errors or {},
        categories=categories_agrupades(db),
    )
    return html, 400 if errors else 200


def _obte_moviment_o_404(db, moviment_id):
    moviment = db.execute(
        "SELECT id, tipus, import_centims, data, categoria_id, descripcio "
        "FROM moviment WHERE id = ?",
        (moviment_id,),
    ).fetchone()
    if moviment is None:
        abort(404)
    return moviment


@bp.route("/nou", methods=["GET", "POST"])
def nou():
    db = get_db()
    if request.method == "GET":
        return _mostra_formulari(db, "Nou moviment", valors_inicials())

    valors = _valors_del_formulari()
    dades, errors = _valida_moviment(db, valors)
    if errors:
        return _mostra_formulari(db, "Nou moviment", valors, errors)

    db.execute(
        "INSERT INTO moviment "
        "(tipus, import_centims, data, categoria_id, descripcio) "
        "VALUES (:tipus, :import_centims, :data, :categoria_id, :descripcio)",
        dades,
    )
    db.commit()
    flash("Moviment creat.", "ok")
    return redirect(_url_de_tornada(dades["data"]))


@bp.route("/<int:moviment_id>/editar", methods=["GET", "POST"])
def editar(moviment_id):
    db = get_db()
    moviment = _obte_moviment_o_404(db, moviment_id)
    if request.method == "GET":
        valors = {
            "tipus": moviment["tipus"],
            "import": centims_a_text(moviment["import_centims"]).removesuffix(" €"),
            "data": iso_a_data(moviment["data"]),
            "categoria": moviment["categoria_id"],
            "descripcio": moviment["descripcio"] or "",
        }
        return _mostra_formulari(db, "Editar moviment", valors)

    valors = _valors_del_formulari()
    dades, errors = _valida_moviment(db, valors)
    if errors:
        return _mostra_formulari(db, "Editar moviment", valors, errors)

    db.execute(
        "UPDATE moviment SET tipus = :tipus, import_centims = :import_centims, "
        "data = :data, categoria_id = :categoria_id, descripcio = :descripcio "
        "WHERE id = :id",
        {**dades, "id": moviment_id},
    )
    db.commit()
    flash("Moviment actualitzat.", "ok")
    return redirect(_url_de_tornada(dades["data"]))


@bp.post("/<int:moviment_id>/esborrar")
def esborrar(moviment_id):
    db = get_db()
    moviment = _obte_moviment_o_404(db, moviment_id)
    db.execute("DELETE FROM moviment WHERE id = ?", (moviment_id,))
    db.commit()
    flash("Moviment esborrat.", "ok")
    return redirect(_url_de_tornada(moviment["data"]))
