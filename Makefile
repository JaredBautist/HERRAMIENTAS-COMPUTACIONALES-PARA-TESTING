.PHONY: install fmt lint unit coverage behave behave-html locust test pipeline clean

install:
	poetry install

unit:
	poetry run pytest

coverage:
	poetry run pytest --cov=inventario --cov-report=term-missing --cov-report=html

behave:
	poetry run behave --format=progress

behave-html:
	poetry run python -c "import pathlib; pathlib.Path('reports').mkdir(exist_ok=True)"
	poetry run behave --format=pretty --format=html --outfile reports/behave-report.html

locust:
	locust -f locustfile.py --host=http://localhost:5000

test: coverage

pipeline: coverage behave-html

clean:
	poetry run coverage erase
	poetry run python -c "import shutil; shutil.rmtree('htmlcov', ignore_errors=True)"
	poetry run python -c "import shutil; shutil.rmtree('reports', ignore_errors=True)"
