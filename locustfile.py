from __future__ import annotations

import random
from uuid import uuid4

from locust import HttpUser, between, task


def _nombre_unico() -> str:
    return f"Producto-{uuid4().hex[:6]}"


class InventarioUser(HttpUser):
    """Usuarios virtuales que ejercitan la API de inventario."""

    wait_time = between(1, 3)

    def on_start(self):
        self.productos_creados: list[int] = []
        self._crear_producto_inicial()

    def _crear_producto_inicial(self):
        payload = {"nombre": _nombre_unico(), "precio": 100000, "stock": 10}
        with self.client.post("/api/productos", json=payload, name="crear_producto_inicial", catch_response=True) as response:
            if response.status_code in (200, 201):
                self.productos_creados.append(response.json()["id"])
            elif response.status_code == 409:
                response.success()
            else:
                response.failure(f"Fallo al crear producto inicial: {response.status_code}")

    @task(3)
    def listar_productos(self):
        with self.client.get(
            "/api/productos",
            params={"page": 1, "per_page": 10},
            name="listar_productos",
            catch_response=True,
        ) as response:
            try:
                response.raise_for_status()
            except Exception as error:
                response.failure(f"Error al listar productos: {error}")

    @task(2)
    def crear_producto(self):
        payload = {
            "nombre": _nombre_unico(),
            "precio": random.randint(50_000, 500_000),
            "stock": random.randint(1, 20),
        }
        with self.client.post("/api/productos", json=payload, name="crear_producto", catch_response=True) as response:
            if response.status_code in (200, 201):
                self.productos_creados.append(response.json()["id"])
            elif response.status_code == 409:
                response.success()
            else:
                response.failure(f"Error al crear producto: {response.status_code}")

    @task(1)
    def actualizar_stock(self):
        if not self.productos_creados:
            return

        producto_id = random.choice(self.productos_creados)
        nueva_cantidad = random.randint(0, 50)
        with self.client.put(
            f"/api/productos/{producto_id}/stock",
            json={"cantidad": nueva_cantidad},
            name="actualizar_stock",
            catch_response=True,
        ) as response:
            if response.status_code != 200:
                response.failure(f"Error al actualizar stock: {response.status_code}")

    @task(1)
    def eliminar_producto(self):
        if not self.productos_creados:
            return

        producto_id = self.productos_creados.pop(0)
        with self.client.delete(
            f"/api/productos/{producto_id}",
            name="eliminar_producto",
            catch_response=True,
        ) as response:
            if response.status_code not in (200, 404):
                response.failure(f"Error al eliminar producto: {response.status_code}")
