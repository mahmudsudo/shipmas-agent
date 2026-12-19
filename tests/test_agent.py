from shipmate import ledger
from shipmate.agent import handle_request


def test_chat_workflow(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "agent.sqlite3"))
    result = handle_request("Track invoice INV-104 for Acme, 850 USD, due 2026-12-22")
    assert "Recorded invoice INV-104" in result
    assert "INV-104" in handle_request("Show my invoices")
    assert "Hi Acme" in handle_request("Draft a reminder for INV-104")
    assert "Marked INV-104 as paid" in handle_request("Mark INV-104 paid")
