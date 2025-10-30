from __future__ import annotations

from behave import given, then, when
from sqlalchemy import select

from inventario.database import db
from inventario.models import Product


def _obtener_producto_por_nombre(nombre: str) -> Product | None:
    return db.session.execute(select(Product).where(Product.nombre == nombre)).scalar_one_or_none()


@given("el inventario esta vacio")
def step_inventario_vacio(context):
    db.session.execute(db.delete(Product))
    db.session.commit()


@given('existe un producto "{nombre}" con precio {precio:d} y stock {stock:d}')
def step_existe_producto(context, nombre: str, precio: int, stock: int):
    respuesta = context.client.post(
        "/api/productos", json={"nombre": nombre, "precio": precio, "stock": stock}
    )
    assert respuesta.status_code == 201
    context.producto = respuesta.get_json()


@given("existen {cantidad:d} productos en inventario")
def step_existen_varios_productos(context, cantidad: int):
    db.session.execute(db.delete(Product))
    for indice in range(cantidad):
        db.session.add(
            Product(
                nombre=f"Producto {indice}",
                precio=1000 + indice,
                stock=indice,
            )
        )
    db.session.commit()


@when('creo un producto con nombre "{nombre}" precio {precio:d} y stock {stock:d}')
def step_crear_producto(context, nombre: str, precio: int, stock: int):
    context.response = context.client.post(
        "/api/productos", json={"nombre": nombre, "precio": precio, "stock": stock}
    )


@when("intento crear un producto sin precio")
def step_crear_producto_sin_precio(context):
    context.response = context.client.post(
        "/api/productos", json={"nombre": "Producto sin precio", "stock": 1}
    )


@when('actualizo el stock del producto "{nombre}" a {stock:d}')
def step_actualizar_stock(context, nombre: str, stock: int):
    producto = _obtener_producto_por_nombre(nombre)
    assert producto is not None
    context.response = context.client.put(
        f"/api/productos/{producto.id}/stock", json={"cantidad": stock}
    )


@when('elimino el producto "{nombre}"')
def step_eliminar_producto(context, nombre: str):
    producto = _obtener_producto_por_nombre(nombre)
    assert producto is not None
    context.response = context.client.delete(f"/api/productos/{producto.id}")


@when("solicito la lista de productos con pagina {pagina:d} y limite {limite:d}")
def step_listar_productos(context, pagina: int, limite: int):
    context.response = context.client.get(
        "/api/productos", query_string={"page": pagina, "per_page": limite}
    )


@then("la respuesta tiene codigo {codigo:d}")
def step_respuesta_codigo(context, codigo: int):
    assert context.response.status_code == codigo


@then('la respuesta contiene el producto "{nombre}" con stock {stock:d}')
def step_respuesta_contiene_producto(context, nombre: str, stock: int):
    datos = context.response.get_json()
    assert datos["nombre"] == nombre
    assert datos["stock"] == stock


@then('el mensaje de error contiene "{fragmento}"')
def step_mensaje_error(context, fragmento: str):
    datos = context.response.get_json()
    assert fragmento.lower() in datos["error"].lower()


@then('el producto "{nombre}" tiene stock {stock:d}')
def step_producto_stock(context, nombre: str, stock: int):
    datos = context.response.get_json()
    assert datos["nombre"] == nombre
    assert datos["stock"] == stock


@then('el producto "{nombre}" no existe en el inventario')
def step_producto_no_existe(context, nombre: str):
    producto = _obtener_producto_por_nombre(nombre)
    assert producto is None


@then("el inventario contiene {cantidad:d} productos")
def step_inventario_conteo(context, cantidad: int):
    datos = context.response.get_json()
    assert len(datos["items"]) == cantidad


@then("la paginacion indica {paginas:d} paginas en total")
def step_paginacion_total(context, paginas: int):
    datos = context.response.get_json()
    assert datos["pagination"]["pages"] == paginas
