from flask import Blueprint, render_template

bp = Blueprint("categories", __name__, url_prefix="/categories")


@bp.get("")
def index():
    return render_template("categories/index.html")
