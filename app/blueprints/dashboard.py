from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.blueprints.moviments import (
    categories_agrupades,
    ultims_moviments,
    valors_inicials,
)
from app.consultes import (
    despesa_per_categoria,
    evolucio_mensual,
    pressupostos_mes,
    resum_mes,
)
from app.db import get_db
from app.format import es_mes_valid

bp = Blueprint("dashboard", __name__)


@bp.get("/dashboard")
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
        per_categoria=despesa_per_categoria(db, mes),
        moviments=ultims_moviments(db, mes),
        categories=categories_agrupades(db),
        valors=valors_inicials(),
        torna="dashboard",
    )


@bp.get("/api/dashboard")
def dades_grafics():
    """Dades dels gràfics; tots els imports són en cèntims."""
    mes = request.args.get("mes") or date.today().strftime("%Y-%m")
    if not es_mes_valid(mes):
        return {"error": "Mes no vàlid"}, 400

    db = get_db()
    return {
        "per_categoria": despesa_per_categoria(db, mes),
        "evolucio": evolucio_mensual(db, mes),
    }
