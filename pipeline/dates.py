"""Date helpers for reporting periods."""
from __future__ import annotations

import datetime as dt


def quarter_label(day: dt.date) -> str:
    return f"{day.year}-Q{(day.month - 1) // 3 + 1}"


def last_complete_quarter(today: dt.date) -> str:
    """The quarter before the one `today` falls in."""
    return f"{today.year}-Q{(today.month - 1) // 3}"
