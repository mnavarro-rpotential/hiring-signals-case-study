.PHONY: build test clean

# Passed to the pipeline as HS_AS_OF. pipeline/run.py does not read it yet.
AS_OF ?= 2026-11-03

build:
	HS_AS_OF=$(AS_OF) uv run python -m pipeline.run

test:
	uv run pytest -q

clean:
	rm -f warehouse.duckdb warehouse.duckdb.wal
