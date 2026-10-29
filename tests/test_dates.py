import datetime as dt

from pipeline.dates import last_complete_quarter, quarter_label


def test_quarter_label():
    assert quarter_label(dt.date(2026, 9, 30)) == "2026-Q3"
    assert quarter_label(dt.date(2026, 10, 1)) == "2026-Q4"


def test_last_complete_quarter_mid_year():
    assert last_complete_quarter(dt.date(2026, 11, 3)) == "2026-Q3"


def test_last_complete_quarter_january():
    assert last_complete_quarter(dt.date(2027, 1, 3)) == "2026-Q4"
