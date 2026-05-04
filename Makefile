.PHONY: build test clean

build:
	uv run python -m pipeline.run

test:
	uv run pytest -q

clean:
	rm -f warehouse.duckdb warehouse.duckdb.wal
