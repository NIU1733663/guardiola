import os

from flask import Flask, redirect

from app import db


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

    @app.route("/")
    def arrel():
        return redirect("/dashboard")

    return app
