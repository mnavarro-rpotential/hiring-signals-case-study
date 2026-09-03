import duckdb

from pipeline.run import NORM_NAME_MACRO


def norm(s):
    con = duckdb.connect()
    con.execute(NORM_NAME_MACRO)
    return con.execute("SELECT norm_name(?)", [s]).fetchall()[0][0]


def test_strips_legal_suffixes():
    assert norm("Halvorsen Controls Inc.") == "halvorsen controls"
    assert norm("Northwind Controls LLC") == "northwind controls"


def test_collapses_punctuation_and_case():
    assert norm("GRANITE MOTION TECHNOLOGIES, INC") == "granite motion technologies"
