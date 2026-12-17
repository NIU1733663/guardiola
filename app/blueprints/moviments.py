from flask import Blueprint, render_template

bp = Blueprint("moviments", __name__, url_prefix="/moviments")


@bp.get("")
def index():
    return render_template("moviments/index.html")
