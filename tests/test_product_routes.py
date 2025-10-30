from __future__ import annotations

from inventario.database import db
from inventario.models import Product


def crear_producto_en_bd(nombre: str, precio: float, stock: int) -> int:
    producto = Product(nombre=nombre, precio=precio, stock=stock)
    db.session.add(producto)
    db.session.flush()
    producto_id = producto.id
    db.session.commit()
    return producto_id


def test_crear_producto_exitoso(client):
    payload = {"nombre": "Teclado", "precio": 120_000, "stock": 5}
    respuesta = client.post("/api/productos", json=payload)

    assert respuesta.status_code == 201
    datos = respuesta.get_json()
    assert datos["nombre"] == payload["nombre"]
    assert datos["precio"] == float(payload["precio"])
    assert datos["stock"] == payload["stock"]


def test_crear_producto_nombre_duplicado(client, app):
    with app.app_context():
        crear_producto_en_bd("Mouse", 45000, 10)

    respuesta = client.post("/api/productos", json={"nombre": "Mouse", "precio": 41000, "stock": 5})

    assert respuesta.status_code == 409
    assert "Ya existe un producto" in respuesta.get_json()["error"]


def test_crear_producto_datos_invalidos(client):
    respuesta = client.post("/api/productos", json={"nombre": "", "precio": -10, "stock": -1})

    assert respuesta.status_code == 400
    mensaje = respuesta.get_json()["error"]
    assert "nombre" in mensaje
    assert "precio" in mensaje
    assert "stock" in mensaje


def test_listar_productos_con_paginacion(client, app):
    with app.app_context():
        for indice in range(15):
            crear_producto_en_bd(f"Producto {indice}", 1000 + indice, indice)

    respuesta = client.get("/api/productos", query_string={"page": 1, "per_page": 10})
    datos = respuesta.get_json()

    assert respuesta.status_code == 200
    assert len(datos["items"]) == 10
    paginacion = datos["pagination"]
    assert paginacion["page"] == 1
    assert paginacion["per_page"] == 10
    assert paginacion["total"] == 15
    assert paginacion["pages"] == 2
    assert paginacion["has_next"] is True
    assert paginacion["has_prev"] is False


def test_actualizar_stock_exitoso(client, app):
    with app.app_context():
        producto_id = crear_producto_en_bd("Laptop", 3200000, 3)

    respuesta = client.put(f"/api/productos/{producto_id}/stock", json={"cantidad": 8})

    assert respuesta.status_code == 200
    assert respuesta.get_json()["stock"] == 8


def test_actualizar_stock_producto_inexistente(client):
    respuesta = client.put("/api/productos/999/stock", json={"cantidad": 4})

    assert respuesta.status_code == 404
    assert "no encontrado" in respuesta.get_json()["error"].lower()


def test_actualizar_stock_cantidad_invalida(client, app):
    with app.app_context():
        producto_id = crear_producto_en_bd("Monitor", 800000, 2)

    respuesta = client.put(f"/api/productos/{producto_id}/stock", json={"cantidad": "cinco"})

    assert respuesta.status_code == 400
    assert "entero" in respuesta.get_json()["error"].lower()


def test_eliminar_producto_exitoso(client, app):
    with app.app_context():
        producto_id = crear_producto_en_bd("Impresora", 600000, 1)

    respuesta = client.delete(f"/api/productos/{producto_id}")

    assert respuesta.status_code == 200
    assert "eliminado" in respuesta.get_json()["mensaje"].lower()

    # Verifica que realmente se haya eliminado
    verificacion = client.delete(f"/api/productos/{producto_id}")
    assert verificacion.status_code == 404
