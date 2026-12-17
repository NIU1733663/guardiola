from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.db import get_db
from app.format import data_a_iso, text_a_centims

bp = Blueprint("objectius", __name__, url_prefix="/objectius")


def _valida_objectiu(valors):
    dades = {"nom": valors["nom"], "data_limit": None}
    errors = {}
    if not dades["nom"]:
        errors["nom"] = "El nom és obligatori"

    try:
        dades["import_centims"] = text_a_centims(valors["import"])
    except ValueError as error:
        errors["import"] = str(error)

    if valors["data_limit"]:
        try:
            dades["data_limit"] = data_a_iso(valors["data_limit"])
        except ValueError as error:
            errors["data_limit"] = str(error)
        else:
            if dades["data_limit"] <= date.today().isoformat():
                errors["data_limit"] = "La data límit ha de ser posterior a avui"

    return dades, errors


@bp.get("")
def index():
    objectius = get_db().execute(
        "SELECT id, nom, import_objectiu_centims, data_limit "
        "FROM objectiu_estalvi ORDER BY id"
    ).fetchall()
    return render_template("objectius/index.html", objectius=objectius)


@bp.route("/nou", methods=["GET", "POST"])
def nou():
    if request.method == "GET":
        valors = {"nom": "", "import": "", "data_limit": ""}
        return render_template("objectius/form.html", valors=valors, errors={})

    valors = {
        camp: request.form.get(camp, "").strip()
        for camp in ("nom", "import", "data_limit")
    }
    dades, errors = _valida_objectiu(valors)
    if errors:
        html = render_template("objectius/form.html", valors=valors, errors=errors)
        return html, 400

    db = get_db()
    db.execute(
        "INSERT INTO objectiu_estalvi (nom, import_objectiu_centims, data_limit) "
        "VALUES (:nom, :import_centims, :data_limit)",
        dades,
    )
    db.commit()
    flash("Objectiu creat.", "ok")
    return redirect(url_for("objectius.index"))
