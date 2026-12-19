from datetime import date

import pytest

from shipmate import ledger
from shipmate.agent import handle_request


def test_chat_workflow(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "agent.sqlite3"))
    result = handle_request("Track invoice INV-104 for Acme, 850 USD, due 2026-12-22")
    assert "Recorded invoice INV-104" in result
    assert "INV-104" in handle_request("Show my invoices")
    assert "Hi Acme" in handle_request("Draft a reminder for INV-104")
    assert "Marked INV-104 as paid" in handle_request("Mark INV-104 paid")


def test_overdue_uses_open_status_and_as_of_date(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "overdue.sqlite3"))
    ledger.add_invoice("OLD-1", "Northwind", 125, "USD", "2026-12-01")
    ledger.add_invoice("FUTURE-1", "Contoso", 250, "USD", "2026-12-31")
    ledger.add_invoice("PAID-1", "Fabrikam", 75, "USD", "2026-12-01")
    ledger.mark_paid("PAID-1")

    rows = ledger.overdue_invoices(as_of=date(2026, 12, 19))
    assert [row["invoice_id"] for row in rows] == ["OLD-1"]


def test_invoice_validation_and_duplicate_protection(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "validation.sqlite3"))
    with pytest.raises(ValueError):
        ledger.add_invoice("BAD-DATE", "Acme", 10, "USD", "not-a-date")
    with pytest.raises(ValueError):
        ledger.add_invoice("ZERO", "Acme", 0, "USD", "2026-12-22")

    ledger.add_invoice("INV-1", "Acme", 10, "USD", "2026-12-22")
    with pytest.raises(Exception):
        ledger.add_invoice("INV-1", "Other", 20, "USD", "2026-12-23")
    assert ledger.get_invoice("INV-1")["client"] == "Acme"

@pytest.mark.parametrize("amount", [float("nan"), float("inf"), float("-inf"), 0.001])
def test_reject_nonfinite_or_subcent_amount(tmp_path, monkeypatch, amount):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "amount.sqlite3"))
    with pytest.raises(ValueError):
        ledger.add_invoice("BAD", "Acme", amount, "USD", "2026-12-22")


def test_mark_paid_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "paid.sqlite3"))
    ledger.add_invoice("INV-1", "Acme", 10, "USD", "2026-12-22")
    ledger.mark_paid("INV-1")
    import sqlite3
    with sqlite3.connect(ledger.DB_PATH) as conn:
        conn.execute("UPDATE invoices SET paid_at = 'original' WHERE invoice_id = 'INV-1'")
    assert ledger.mark_paid("INV-1")["paid_at"] == "original"


def test_rejects_invalid_invoice_id_and_currency(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "codes.sqlite3"))
    with pytest.raises(ValueError, match="Invoice ID"):
        ledger.add_invoice("BAD ID", "Acme", 10, "USD", "2026-12-22")
    with pytest.raises(ValueError, match="Currency"):
        ledger.add_invoice("INV-2", "Acme", 10, "US", "2026-12-22")
