import duckdb

from pipeline.run import TITLE_LABEL_CASE


def parse(raw):
    return duckdb.sql(f"SELECT {TITLE_LABEL_CASE} FROM (SELECT ? AS raw)", params=[raw]).fetchall()[0][0]


def test_v3_answers():
    assert parse("Yes") is True
    assert parse("yes") is True
    assert parse("No") is False
    assert parse("No - uses AI tools but does not build them") is False
