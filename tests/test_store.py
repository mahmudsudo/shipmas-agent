from datetime import date

import pytest

from shipmate import ledger


def test_invoice_lifecycle_and_overdue(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "ledger.db"))
    ledger.add_invoice("INV-1", "Acme", 850.00, "USD", "2026-12-18")
    assert len(ledger.overdue_invoices(date(2026, 12, 19))) == 1
    paid = ledger.mark_paid("INV-1")
    assert paid["status"] == "paid"
    assert ledger.overdue_invoices(date(2026, 12, 19)) == []


def test_duplicate_and_invalid_values(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "ledger.db"))
    ledger.add_invoice("AA", "Client", 10, "USD", "2026-12-20")
    with pytest.raises(Exception):
        ledger.add_invoice("AA", "Client", 10, "USD", "2026-12-20")
    with pytest.raises(ValueError):
        ledger.add_invoice("BB", "Client", -1, "USD", "2026-12-20")
