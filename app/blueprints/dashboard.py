from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.blueprints.moviments import (
    categories_agrupades,
    ultims_moviments,
    valors_inicials,
)
from app.consultes import pressupostos_mes, resum_mes
from app.db import get_db
from app.format import es_mes_valid

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@bp.get("")
def index():
    mes = request.args.get("mes") or date.today().strftime("%Y-%m")
    if not es_mes_valid(mes):
        flash("Mes no vàlid", "error")
        return redirect(url_for("dashboard.index"))

    db = get_db()
    return render_template(
        "dashboard.html",
        mes=mes,
        resum=resum_mes(db, mes),
        pressupostos=pressupostos_mes(db, mes),
        moviments=ultims_moviments(db, mes),
        categories=categories_agrupades(db),
        valors=valors_inicials(),
        torna="dashboard",
    )
