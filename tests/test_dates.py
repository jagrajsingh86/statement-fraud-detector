import asyncio
from types import SimpleNamespace
from analyzers import dates


def _ctx(data, country=None):
    return SimpleNamespace(extracted_data=data, claimed_country=country, claimed_bank=None)


def test_dates_chronological_passes():
    data = {
        "statement_period_start": "2025-01-01", "statement_period_end": "2025-01-31",
        "transactions": [
            {"date": "2025-01-02"}, {"date": "2025-01-05"}, {"date": "2025-01-15"},
        ],
    }
    res = asyncio.run(dates.run(_ctx(data, "US")))
    assert res.status in ("pass", "warning")


def test_dates_out_of_order_fails():
    data = {
        "statement_period_start": "2025-01-01", "statement_period_end": "2025-01-31",
        "transactions": [{"date": "2025-01-15"}, {"date": "2025-01-02"}],
    }
    res = asyncio.run(dates.run(_ctx(data)))
    assert res.status == "fail"


def test_dates_outside_period_fails():
    data = {
        "statement_period_start": "2025-01-01", "statement_period_end": "2025-01-10",
        "transactions": [{"date": "2025-01-05"}, {"date": "2025-02-01"}],
    }
    res = asyncio.run(dates.run(_ctx(data)))
    assert res.status == "fail"
