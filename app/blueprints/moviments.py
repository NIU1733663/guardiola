from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.db import get_db
from app.format import data_a_iso, es_mes_valid, iso_a_data, text_a_centims

bp = Blueprint("moviments", __name__, url_prefix="/moviments")

MOVIMENTS_PER_PAGINA = 20


def _categories_agrupades(db):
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


def _cerca_moviments(db, filtres, pagina):
    where, parametres = _condicions(filtres)
    desplacament = (pagina - 1) * MOVIMENTS_PER_PAGINA
    files = db.execute(
        "SELECT m.id, m.tipus, m.data, m.descripcio, "
        "CASE WHEN m.tipus = 'despesa' THEN -m.import_centims "
        "ELSE m.import_centims END AS import_centims, "
        "c.nom AS categoria_nom "
        "FROM moviment m JOIN categoria c ON c.id = m.categoria_id "
        + where
        + "ORDER BY m.data DESC, m.id DESC LIMIT ? OFFSET ?",
        parametres + [MOVIMENTS_PER_PAGINA, desplacament],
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
        categories=_categories_agrupades(db),
        filtres=filtres,
        filtres_url={clau: valor for clau, valor in filtres.items() if valor},
        pagina=pagina,
        total_pagines=total_pagines,
    )


@bp.route("/nou", methods=["GET", "POST"])
def nou():
    db = get_db()
    categories = _categories_agrupades(db)

    if request.method == "POST":
        tipus = request.form.get("tipus", "despesa")
        import_text = request.form.get("import", "")
        data_text = request.form.get("data", "")
        categoria_id_text = request.form.get("categoria", "")
        descripcio = request.form.get("descripcio", "").strip()

        valors = {
            "tipus": tipus,
            "import": import_text,
            "data": data_text,
            "categoria": categoria_id_text,
            "descripcio": descripcio,
        }
        errors = {}

        # Import
        try:
            import_centims = text_a_centims(import_text)
        except ValueError as e:
            errors["import"] = str(e)

        # Data
        data_iso = None
        try:
            data_iso = data_a_iso(data_text)
        except ValueError:
            errors["data"] = "La data no és vàlida"

        # Categoria
        categoria = None
        if categoria_id_text == "":
            errors["categoria"] = "La categoria no existeix"
        else:
            try:
                categoria_id = int(categoria_id_text)
                categoria_row = db.execute(
                    "SELECT id, nom, tipus FROM categoria WHERE id = ?",
                    (categoria_id,),
                ).fetchone()
            except (ValueError, OverflowError):
                categoria_row = None
            if categoria_row is None:
                errors["categoria"] = "La categoria no existeix"
            else:
                categoria = categoria_row
                if categoria["tipus"] != tipus:
                    errors["categoria"] = "El tipus no coincideix amb la categoria"

        if descripcio and len(descripcio) > 100:
            errors["descripcio"] = "La descripció no pot superar 100 caràcters"

        if errors:
            return (
                render_template(
                    "moviments/form.html",
                    valors=valors,
                    errors=errors,
                    categories=categories,
                    titol="Nou moviment",
                    accio=url_for("moviments.nou"),
                ),
                400,
            )

        db.execute(
            "INSERT INTO moviment "
            "(tipus, import_centims, data, categoria_id, descripcio) "
            "VALUES (?, ?, ?, ?, ?)",
            (tipus, import_centims, data_iso, categoria["id"], descripcio or None),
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
