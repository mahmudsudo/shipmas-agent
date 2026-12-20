from shipmate import ledger


def test_sender_isolation(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "ledger.sqlite3"))
    with ledger.sender_scope("sender-a"):
        ledger.add_invoice("INV-104", "Acme", 850, "USD", "2026-12-22")
        assert ledger.get_invoice("INV-104") is not None
    with ledger.sender_scope("sender-b"):
        assert ledger.list_invoices() == []
        assert ledger.mark_paid("INV-104") is None
    with ledger.sender_scope("sender-a"):
        assert ledger.get_invoice("INV-104")["status"] == "open"
