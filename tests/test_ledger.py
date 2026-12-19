from datetime import date

import pytest

from shipmate import ledger


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "test.sqlite3"))


def test_add_list_and_mark_paid():
    row = ledger.add_invoice("inv-1", "Acme", 850, "usd", "2026-12-22")
    assert row["invoice_id"] == "INV-1"
    assert row["currency"] == "USD"
    assert ledger.list_invoices()[0]["client"] == "Acme"
    paid = ledger.mark_paid("INV-1")
    assert paid["status"] == "paid"
    assert ledger.overdue_invoices(date(2026, 12, 30)) == []


def test_overdue_only_open_items():
    ledger.add_invoice("INV-1", "Acme", 10, "USD", "2026-12-01")
    ledger.add_invoice("INV-2", "Beta", 20, "USD", "2026-12-02")
    ledger.mark_paid("INV-2")
    assert [r["invoice_id"] for r in ledger.overdue_invoices(date(2026, 12, 3))] == ["INV-1"]


def test_reject_invalid_invoice():
    with pytest.raises(ValueError):
        ledger.add_invoice("INV-1", "Acme", -1, "USD", "2026-12-22")
