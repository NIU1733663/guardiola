from flask import Blueprint, render_template

bp = Blueprint("objectius", __name__, url_prefix="/objectius")


@bp.get("")
def index():
    return render_template("objectius/index.html")
