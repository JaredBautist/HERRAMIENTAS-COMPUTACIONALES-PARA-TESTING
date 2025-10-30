# Documento Técnico · API Inventario

Este documento (≈2 páginas) resume la arquitectura de la solución Flask, la configuración del pipeline de CI/CD con herramientas de testing profesionales y el análisis de métricas obtenidas tras las ejecuciones de cobertura, pruebas BDD y carga.

## 1. Arquitectura de la Solución

**Tecnologías Base**
- **Framework web:** Flask 3.x, patrón aplicación-factoría definido en `inventario.app:create_app`.
- **Persistencia:** SQLite (por defecto) gestionada con SQLAlchemy ORM y modelo `Product`.
- **Validación y paginación:** lógica de negocio concentrada en `routes.py`, paginación con `flask-paginate`.

**Estructura de Carpetas Principal**
```
src/inventario/
├── __init__.py          # Expone create_app
├── app.py               # App factory, registro de blueprint y healthcheck
├── database.py          # Instancia global de SQLAlchemy
├── models.py            # Modelo Product
└── routes.py            # Endpoints CRUD y validaciones
tests/                   # Pytest (fixtures + casos CRUD)
features/                # Behave (Gherkin + steps Python)
locustfile.py            # Plan de carga con Locust
```

**Endpoints**
- `POST /api/productos` — alta de productos con validaciones de nombre único, precio y stock.
- `GET /api/productos` — listado con paginación (`page`, `per_page`, límite 100).
- `PUT /api/productos/<id>/stock` — actualización de stock usando `db.session.get`.
- `DELETE /api/productos/<id>` — baja lógica con respuesta 404 cuando no existe.
- `GET /health` — verificación rápida para monitoreo.

**Consideraciones de Diseño**
- Factoría `create_app` permite configurar distinto `SQLALCHEMY_DATABASE_URI` y activar modo pruebas (`TESTING=True`).
- Separación clara de responsabilidades: modelo, rutas, tests unitarios, BDD, carga.
- `Product.to_dict()` centraliza la serialización hacia JSON.
- Manejo de errores homogéneo mediante `_json_error` (HTTP 4xx/5xx controlados).

## 2. Pipeline de Testing y CI/CD

**Dependencias gestionadas con Poetry** (`pyproject.toml`, `poetry.lock`, `requirements.txt`).

**Scripts clave (`Makefile`)**
- `make test` → `pytest` con cobertura.
- `make coverage` → cobertura + reporte HTML (`htmlcov/index.html`).
- `make behave` / `make behave-html` → escenarios BDD (HTML en `reports/behave-report.html`).
- `make pipeline` → combinación de cobertura y Behave (se recomienda integrarlo en CI).
- `make locust` → interfaz de Locust apuntando al host configurado.

**Integración Continua sugerida**
1. **Instalación:** `poetry install`.
2. **Lint opcional (no incluido aún):** `ruff` o `flake8`.
3. **Unit tests + coverage:** `poetry run make coverage`.
4. **BDD:** `poetry run make behave`.
5. **Reportes:** publicar `htmlcov/` y `reports/behave-report.html` como artefactos.
6. **Carga (manual/semanal):** ejecutar Locust y almacenar métricas agregadas.

## 3. Análisis de Métricas

| Métrica | Resultado | Fuente |
|---------|-----------|--------|
| Cobertura de líneas | **95 %** | `poetry run make coverage` → `htmlcov/index.html` |
| Cobertura de ramas | 86 % | Resumen de coverage en consola |
| Escenarios BDD | **5/5 pasando** | `poetry run make behave-html` → `reports/behave-report.html` |
| Tiempo total Behave | ≈0.06 s | Salida de `behave` |
| Escenarios de Locust | Pendiente de ejecutar con 50 usuarios | UI Locust (`Download Stats`) |

### Resultados de Locust
Tras levantar la API en `http://localhost:5000`:
1. `poetry run flask --app inventario.app run --debug`
2. `locust -f locustfile.py --host=http://localhost:5000`
3. En la UI (`http://localhost:8089`): Users=50, Spawn rate=2, Run time=5m.
4. Al finalizar, descargar:
   - `reports/locust-stats.csv`
   - `reports/locust-distribution.csv` (opcional)
   - Captura PNG del dashboard (guardar en `reports/locust-dashboard.png`)

**Interpretación esperada:** latencias <200 ms bajo 50 usuarios, tasa de fallo ≈0 %. Registrar estos valores en esta sección tras la ejecución real.

### Observaciones finales
- Los endpoints CRUD responden en JSON consistente y validan entradas de usuario.
- El pipeline es reproducible localmente y apto para integrarse en GitHub Actions (sección `Scripts clave`).
- Se recomienda agregar linting y pruebas de integración si evoluciona a entorno productivo.
- Controlar la configuración de base de datos mediante variables de entorno (`DATABASE_URL`) al desplegar en producción.
