import asyncio
from types import SimpleNamespace
from analyzers import balance


def _ctx(data):
    return SimpleNamespace(extracted_data=data, claimed_bank=None, claimed_country=None)


def test_balance_passes_clean():
    data = {
        "opening_balance": 1000.0, "closing_balance": 1150.0,
        "transactions": [
            {"date": "2025-01-01", "debit": None, "credit": 200, "balance": 1200},
            {"date": "2025-01-02", "debit": 50, "credit": None, "balance": 1150},
        ],
    }
    res = asyncio.run(balance.run(_ctx(data)))
    assert res.status == "pass"


def test_balance_fails_on_mismatch():
    data = {
        "opening_balance": 1000.0, "closing_balance": 9999.0,
        "transactions": [
            {"date": "2025-01-01", "debit": None, "credit": 200, "balance": 1200},
            {"date": "2025-01-02", "debit": 50, "credit": None, "balance": 5000},
        ],
    }
    res = asyncio.run(balance.run(_ctx(data)))
    assert res.status == "fail"


def test_balance_skipped_without_extraction():
    res = asyncio.run(balance.run(_ctx(None)))
    assert res.status == "skipped"
