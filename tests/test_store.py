from datetime import date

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
    ledger.add_invoice("A", "Client", 10, "USD", "2026-12-20")
    try:
        ledger.add_invoice("A", "Client", 10, "USD", "2026-12-20")
        assert False, "duplicate invoice should fail"
    except Exception:
        pass
    try:
        ledger.add_invoice("B", "Client", -1, "USD", "2026-12-20")
        assert False, "negative invoice should fail"
    except ValueError:
        pass
