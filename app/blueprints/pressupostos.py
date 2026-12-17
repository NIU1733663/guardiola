from flask import Blueprint, render_template

bp = Blueprint("pressupostos", __name__, url_prefix="/pressupostos")


@bp.get("")
def index():
    return render_template("pressupostos/index.html")
