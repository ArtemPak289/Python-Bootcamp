PYTHON := python3

.PHONY: test run clean

test:
	@PYTHONPATH=. $(PYTHON) -m pytest -v tests/

run:
	@PYTHONPATH=. $(PYTHON) main.py

clean:
	@rm -rf build .pytest_cache .mypy_cache .coverage
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete
