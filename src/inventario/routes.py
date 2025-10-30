from __future__ import annotations

from http import HTTPStatus
from typing import Any, Dict, Tuple

from flask import Blueprint, jsonify, request
from flask_paginate import Pagination, get_page_args

from .database import db
from .models import Product

api_bp = Blueprint("api", __name__)


def _json_error(message: str, status: HTTPStatus) -> Tuple[Any, int]:
    """Helper para respuestas de error consistentes."""
    return jsonify({"error": message}), status


def _validate_product_payload(payload: Dict[str, Any]) -> Tuple[Dict[str, Any], list[str]]:
    """Valida los campos obligatorios al crear un producto."""
    errors: list[str] = []
    nombre = payload.get("nombre")
    precio = payload.get("precio")
    stock = payload.get("stock", 0)

    if not nombre or not isinstance(nombre, str):
        errors.append("El campo 'nombre' es obligatorio y debe ser texto.")
    if precio is None or not isinstance(precio, (int, float)) or float(precio) < 0:
        errors.append("El campo 'precio' es obligatorio y debe ser un número positivo.")
    if not isinstance(stock, int) or stock < 0:
        errors.append("El campo 'stock' debe ser un entero mayor o igual a cero.")

    return {"nombre": nombre, "precio": float(precio) if precio is not None else None, "stock": stock}, errors


@api_bp.post("/productos")
def crear_producto():
    payload = request.get_json(silent=True) or {}
    data, errors = _validate_product_payload(payload)
    if errors:
        return _json_error(", ".join(errors), HTTPStatus.BAD_REQUEST)

    if Product.query.filter_by(nombre=data["nombre"]).first():
        return _json_error("Ya existe un producto con ese nombre.", HTTPStatus.CONFLICT)

    producto = Product(nombre=data["nombre"], precio=data["precio"], stock=data["stock"])
    db.session.add(producto)
    db.session.commit()
    return jsonify(producto.to_dict()), HTTPStatus.CREATED


@api_bp.get("/productos")
def listar_productos():
    page, per_page, _ = get_page_args(per_page_parameter="per_page")
    page = max(page or 1, 1)
    per_page = min(max(per_page or 10, 1), 100)
    query = Product.query.order_by(Product.id.asc())
    total = query.count()

    items = query.offset((page - 1) * per_page).limit(per_page).all()
    pagination = Pagination(page=page, per_page=per_page, total=total, record_name="productos")
    total_pages = (total + per_page - 1) // per_page if total else 0
    has_next = page < total_pages
    has_prev = page > 1

    return jsonify(
        {
            "items": [item.to_dict() for item in items],
            "pagination": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total": pagination.total,
                "pages": total_pages,
                "has_next": has_next,
                "has_prev": has_prev,
            },
        }
    )


@api_bp.put("/productos/<int:producto_id>/stock")
def actualizar_stock(producto_id: int):
    payload = request.get_json(silent=True) or {}
    if "cantidad" not in payload:
        return _json_error("El campo 'cantidad' es obligatorio.", HTTPStatus.BAD_REQUEST)

    cantidad = payload["cantidad"]
    if not isinstance(cantidad, int) or cantidad < 0:
        return _json_error("El campo 'cantidad' debe ser un entero mayor o igual a cero.", HTTPStatus.BAD_REQUEST)

    producto = db.session.get(Product, producto_id)
    if producto is None:
        return _json_error("Producto no encontrado.", HTTPStatus.NOT_FOUND)

    producto.stock = cantidad
    db.session.commit()
    return jsonify(producto.to_dict()), HTTPStatus.OK


@api_bp.delete("/productos/<int:producto_id>")
def eliminar_producto(producto_id: int):
    producto = db.session.get(Product, producto_id)
    if producto is None:
        return _json_error("Producto no encontrado.", HTTPStatus.NOT_FOUND)

    db.session.delete(producto)
    db.session.commit()
    return jsonify({"mensaje": "Producto eliminado."}), HTTPStatus.OK
