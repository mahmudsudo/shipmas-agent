from shipmate import agent as app
from shipmate import ledger


def test_help_and_unknown():
    help_text = app.handle_request("help")
    assert "Track invoice" in help_text
    assert "Track invoice" in app.handle_request("nonsense")


def test_add_list_remind_and_paid(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "agent.db"))
    added = app.handle_request("Track invoice INV-9 for Acme, 125.50 USD, due 2026-12-24")
    assert "Recorded invoice INV-9" in added
    assert "INV-9" in app.handle_request("Show my invoices")
    assert "Hi Acme" in app.handle_request("Draft a reminder for INV-9")
    assert "Marked INV-9 as paid" in app.handle_request("Mark INV-9 paid")


def test_duplicate_invoice_id_has_actionable_message(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB_PATH", str(tmp_path / "duplicate.db"))
    app.handle_request("Track invoice INV-22 for Acme, 100 USD, due 2026-12-24")
    result = app.handle_request("Track invoice INV-22 for Beta, 200 USD, due 2026-12-25")
    assert "already exists" in result


def test_response_marks_end_of_chat_turn():
    message = app.text_message("Saved.", end_session=True)
    assert message.content[0].text == "Saved."
    assert message.content[-1].type == "end-session"


def test_health_endpoint_returns_agent_identity():
    from types import SimpleNamespace
    response = __import__("asyncio").run(app.health(SimpleNamespace(agent=SimpleNamespace(address="agent-test"))))
    assert response.status == "ok"
    assert response.agent_address == "agent-test"
