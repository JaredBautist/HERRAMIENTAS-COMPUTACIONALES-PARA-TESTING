from __future__ import annotations

from dataclasses import dataclass

from .database import db


@dataclass
class Product(db.Model):
    """Modelo que representa un producto en inventario."""

    __tablename__ = "productos"

    id: int = db.Column(db.Integer, primary_key=True)
    nombre: str = db.Column(db.String(120), nullable=False, unique=True)
    precio: float = db.Column(db.Float, nullable=False)
    stock: int = db.Column(db.Integer, nullable=False, default=0)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "precio": self.precio,
            "stock": self.stock,
        }
