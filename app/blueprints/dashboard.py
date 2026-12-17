from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.consultes import resum_mes
from app.db import get_db
from app.format import es_mes_valid

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@bp.get("")
def index():
    mes = request.args.get("mes") or date.today().strftime("%Y-%m")
    if not es_mes_valid(mes):
        flash("Mes no vàlid", "error")
        return redirect(url_for("dashboard.index"))

    return render_template("dashboard.html", mes=mes, resum=resum_mes(get_db(), mes))
