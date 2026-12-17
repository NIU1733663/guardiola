"""Consultes SQL agregades (resums, pressupostos i gràfics)."""


def _totals_per_tipus(db, data_inicial, data_final):
    files = db.execute(
        "SELECT tipus, SUM(import_centims) AS total FROM moviment "
        "WHERE data BETWEEN ? AND ? GROUP BY tipus",
        (data_inicial, data_final),
    ).fetchall()
    totals = {"ingres": 0, "despesa": 0}
    totals.update({fila["tipus"]: fila["total"] for fila in files})
    return totals


def resum_mes(db, mes):
    """Ingressos, despeses i saldo de `mes` (AAAA-MM) i saldo acumulat, en cèntims."""
    ultim_dia = f"{mes}-31"
    del_mes = _totals_per_tipus(db, f"{mes}-01", ultim_dia)
    acumulat = _totals_per_tipus(db, "0000-00-00", ultim_dia)
    return {
        "ingressos": del_mes["ingres"],
        "despeses": del_mes["despesa"],
        "saldo": del_mes["ingres"] - del_mes["despesa"],
        "saldo_acumulat": acumulat["ingres"] - acumulat["despesa"],
    }
