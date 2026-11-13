.PHONY: install data test lint format notebooks

install:
	pip install -e ".[dev]"

# Download 2018-2025 Statcast (20-40 min) and build the shared tables.
data:
	python -m sliderlab.data.download
	python -m sliderlab.data.prepare

test:
	pytest

lint:
	ruff check src tests
	ruff format --check src tests

format:
	ruff check --fix src tests
	ruff format src tests

# Re-execute every notebook in place (needs `make data` first).
notebooks:
	jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
