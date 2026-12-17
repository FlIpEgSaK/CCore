.PHONY: install run run-interactive debug clean lint lint-strict

install:
	python3 -m pip install -r requirements.txt

run:
	python3 main.py $(MAP)

run-interactive:
	python3 interactive.py

test:
	pytest

debug:
	python3 -m pdb main.py $(MAP)

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .mypy_cache

lint:
	python3 -m flake8 .
	python3 -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	python3 -m flake8 .
	python3 -m mypy . --strict
