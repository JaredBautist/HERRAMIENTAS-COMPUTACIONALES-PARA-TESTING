from __future__ import annotations

from flask import Flask, jsonify

from .database import db
from .routes import api_bp


def create_app(test_config: dict | None = None) -> Flask:
    """Factoría principal de la aplicación Flask."""
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI="sqlite:///inventario.db",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False,
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    app.register_blueprint(api_bp, url_prefix="/api")

    @app.get("/health")
    def healthcheck():
        return jsonify({"status": "ok"}), 200

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
