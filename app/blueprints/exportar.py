import csv
import io
from datetime import date

from flask import Blueprint, Response, flash, redirect, request, url_for

from app.db import get_db
from app.format import centims_a_decimal, es_mes_valid

bp = Blueprint("exportar", __name__, url_prefix="/exportar")

CAPCALERA = ["data", "tipus", "categoria", "descripcio", "import"]


def _moviments_del_mes(db, mes):
    return db.execute(
        "SELECT m.data, m.tipus, c.nom AS categoria, m.descripcio, m.import_centims "
        "FROM moviment m JOIN categoria c ON c.id = m.categoria_id "
        "WHERE m.data BETWEEN ? AND ? ORDER BY m.data DESC, m.id DESC",
        (f"{mes}-01", f"{mes}-31"),
    ).fetchall()


def _genera_csv(moviments):
    sortida = io.StringIO()
    escriptor = csv.writer(sortida, delimiter=";")
    escriptor.writerow(CAPCALERA)
    for moviment in moviments:
        escriptor.writerow(
            [
                moviment["data"],
                moviment["tipus"],
                moviment["categoria"],
                moviment["descripcio"] or "",
                centims_a_decimal(moviment["import_centims"]),
            ]
        )
    return sortida.getvalue()


@bp.get("")
def index():
    mes = request.args.get("mes") or date.today().strftime("%Y-%m")
    if not es_mes_valid(mes):
        flash("Mes no vàlid", "error")
        return redirect(url_for("dashboard.index"))

    return Response(
        _genera_csv(_moviments_del_mes(get_db(), mes)),
        content_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="moviments_{mes}.csv"'
        },
    )
