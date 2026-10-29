import duckdb

from pipeline.run import TITLE_LABEL_CASE


def parse(raw):
    return duckdb.sql(f"SELECT {TITLE_LABEL_CASE} FROM (SELECT ? AS raw)", params=[raw]).fetchall()[0][0]


def test_v3_answers():
    assert parse("Yes") is True
    assert parse("yes") is True
    assert parse("No") is False
    assert parse("No - uses AI tools but does not build them") is False


def test_v4_only_builders_count():
    assert parse('{"label": "builds_ai", "confidence": 0.91}') is True
    assert parse('{"label": "uses_ai", "confidence": 0.8}') is False
