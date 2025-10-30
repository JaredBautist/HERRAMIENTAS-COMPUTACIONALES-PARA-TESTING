from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from inventario.app import create_app  # noqa: E402
from inventario.database import db  # noqa: E402


def before_all(context):
    context.app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "SQLALCHEMY_ENGINE_OPTIONS": {"connect_args": {"check_same_thread": False}},
        }
    )
    context.app_context = context.app.app_context()
    context.app_context.push()
    context.client = context.app.test_client()


def before_scenario(context, scenario):
    db.session.remove()
    db.drop_all()
    db.create_all()


def after_all(context):
    db.session.remove()
    db.drop_all()
    context.app_context.pop()
