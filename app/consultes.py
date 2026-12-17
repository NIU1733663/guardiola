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


def _estat_pressupost(gastat, limit):
    """ok (< 80 %), avis (de 80 % a < 100 %) o superat (>= 100 %)."""
    if gastat >= limit:
        return "superat"
    if gastat * 100 >= limit * 80:
        return "avis"
    return "ok"


def pressupostos_mes(db, mes):
    """Gastat, límit, percentatge (enter, sense arrodonir amunt) i estat."""
    files = db.execute(
        "SELECT p.categoria_id, c.nom AS categoria, p.limit_centims AS limit_centims, "
        "COALESCE(SUM(m.import_centims), 0) AS gastat "
        "FROM pressupost p "
        "JOIN categoria c ON c.id = p.categoria_id "
        "LEFT JOIN moviment m ON m.categoria_id = p.categoria_id "
        "AND m.tipus = 'despesa' AND m.data BETWEEN ? AND ? "
        "WHERE p.mes = ? GROUP BY p.id ORDER BY casefold(c.nom)",
        (f"{mes}-01", f"{mes}-31", mes),
    ).fetchall()
    return [
        {
            "categoria_id": fila["categoria_id"],
            "categoria": fila["categoria"],
            "gastat": fila["gastat"],
            "limit": fila["limit_centims"],
            "percentatge": fila["gastat"] * 100 // fila["limit_centims"],
            "estat": _estat_pressupost(fila["gastat"], fila["limit_centims"]),
        }
        for fila in files
    ]


def objectius_amb_progres(db):
    """Objectius amb l'import acumulat i el percentatge (enter) assolit."""
    files = db.execute(
        "SELECT o.id, o.nom, o.data_limit, o.import_objectiu_centims AS objectiu, "
        "COALESCE(SUM(a.import_centims), 0) AS acumulat "
        "FROM objectiu_estalvi o LEFT JOIN aportacio a ON a.objectiu_id = o.id "
        "GROUP BY o.id ORDER BY o.id"
    ).fetchall()
    return [
        {
            **dict(fila),
            "percentatge": fila["acumulat"] * 100 // fila["objectiu"],
            "assolit": fila["acumulat"] >= fila["objectiu"],
        }
        for fila in files
    ]


def despesa_per_categoria(db, mes):
    files = db.execute(
        "SELECT c.nom AS categoria, c.color, SUM(m.import_centims) AS total_centims "
        "FROM moviment m JOIN categoria c ON c.id = m.categoria_id "
        "WHERE m.tipus = 'despesa' AND m.data BETWEEN ? AND ? "
        "GROUP BY c.id ORDER BY total_centims DESC, casefold(c.nom)",
        (f"{mes}-01", f"{mes}-31"),
    ).fetchall()
    return [dict(fila) for fila in files]


def _ultims_mesos(mes, quantitat):
    any_, numero = (int(part) for part in mes.split("-"))
    total = any_ * 12 + numero - 1
    return [
        f"{m // 12:04d}-{m % 12 + 1:02d}"
        for m in range(total - quantitat + 1, total + 1)
    ]


def evolucio_mensual(db, mes, quantitat=6):
    """Ingressos i despeses dels últims mesos, amb 0 als mesos buits."""
    mesos = _ultims_mesos(mes, quantitat)
    files = db.execute(
        "SELECT substr(data, 1, 7) AS mes, tipus, SUM(import_centims) AS total "
        "FROM moviment WHERE data BETWEEN ? AND ? GROUP BY 1, 2",
        (f"{mesos[0]}-01", f"{mesos[-1]}-31"),
    ).fetchall()
    totals = {(fila["mes"], fila["tipus"]): fila["total"] for fila in files}
    return [
        {
            "mes": m,
            "ingressos": totals.get((m, "ingres"), 0),
            "despeses": totals.get((m, "despesa"), 0),
        }
        for m in mesos
    ]
