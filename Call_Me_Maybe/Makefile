.PHONY: install run run-tests run-interactive debug clean lint lint-strict

install:
	uv sync

run:
	uv run python -m src

run-tests:
	uv run python -m unittest discover -s tests -v

run-interactive:
	uv run python -m src.interactive

debug:
	uv run python -m pdb -m src

clean:
	rm -rf src/__pycache__ tests/__pycache__ .mypy_cache .pytest_cache data/output/function_calls.json

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 .
	uv run mypy . --strict
