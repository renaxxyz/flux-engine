.PHONY: test lint typecheck clean

test:
	pytest tests/ -v --cov=flux

lint:
	ruff check src/ tests/

typecheck:
	mypy src/flux/ --ignore-missing-imports

clean:
	rm -rf dist/ build/ *.egg-info .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} +

format:
	ruff format src/ tests/

all: lint typecheck test
