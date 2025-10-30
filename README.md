# API Inventario · Pipeline de Testing

Proyecto demostrativo para integrar Poetry, Flask, pytest, Coverage.py, Behave y Locust en un pipeline completo de pruebas para una API REST que gestiona productos de inventario.

## Requisitos

- Python 3.9 o superior.
- [Poetry](https://python-poetry.org/docs/#installation) (`pip install poetry` si no está disponible).
- SQLite (incluido en Python).

## Instalación

```bash
poetry install
poetry run flask --app inventario.app run --debug
```

## Estructura de carpetas

```
api-inventario/
├── features/              # Escenarios BDD (Behave)
├── locustfile.py          # Plan de pruebas de carga
├── src/inventario/        # Código fuente de la API
├── tests/                 # Pruebas unitarias (pytest)
├── Makefile               # Pipeline de pruebas
└── pyproject.toml         # Configuración Poetry y dependencias
```

## Pipeline sugerido

```bash
poetry run make test       # Ejecuta pytest + coverage
poetry run behave          # Ejecuta escenarios BDD
poetry run make behave-html # Genera reporte HTML de Behave en reports/behave-report.html
locust -f locustfile.py    # Levanta interfaz de pruebas de carga (http://localhost:8089)
```

Consulta el archivo `Makefile` para ver todos los comandos disponibles.

## Comandos utiles

- `poetry run flask --app inventario.app run --debug` para levantar la API.
- `poetry run make coverage` genera el reporte `htmlcov/index.html`.
- `poetry run make pipeline` ejecuta cobertura y Behave con reporte HTML.
- `locust -f locustfile.py --host=http://localhost:5000` inicia la prueba de carga interactiva.
