from shipmate import agent as app

def test_help_and_unknown():
    assert "Commands:" in app.handle("help")
    assert "couldn't parse" in app.handle("nonsense")

def test_add_list_remind_and_paid(tmp_path, monkeypatch):
    from shipmate.store import InvoiceStore
    app.store=InvoiceStore(str(tmp_path/"agent.db"))
    assert "Added INV-9" in app.handle("add INV-9 | Acme | 125.50 | USD | 2026-12-24")
    assert "INV-9" in app.handle("list")
    assert "DRAFT ONLY" in app.handle("remind INV-9")
    assert "marked paid" in app.handle("paid INV-9")
