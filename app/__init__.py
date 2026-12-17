import os

from flask import Flask, redirect
from werkzeug.exceptions import NotFound

from app import db
from app.blueprints import (
    categories,
    dashboard,
    exportar,
    moviments,
    objectius,
    pressupostos,
)
from app.format import centims_a_text, iso_a_data


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("GUARDIOLA_SECRET_KEY", "dev"),
        DATABASE=os.path.join(app.instance_path, "guardiola.sqlite"),
    )

    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.from_mapping(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    app.jinja_env.filters["euros"] = centims_a_text
    app.jinja_env.filters["data"] = iso_a_data

    app.register_blueprint(categories.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(moviments.bp)
    app.register_blueprint(pressupostos.bp)
    app.register_blueprint(objectius.bp)
    app.register_blueprint(exportar.bp)

    @app.errorhandler(OverflowError)
    def identificador_fora_de_rang(error):
        # SQLite no admet enters de més de 64 bits: cap recurs pot tenir aquest id.
        return NotFound()

    @app.route("/")
    def arrel():
        return redirect("/dashboard")

    return app
