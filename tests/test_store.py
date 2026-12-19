from datetime import date
import pytest
from shipmate.store import InvoiceStore

def test_invoice_lifecycle_and_overdue(tmp_path):
    store=InvoiceStore(str(tmp_path/"ledger.db"))
    store.add("INV-1","Acme","850.00","usd","2026-12-18")
    assert len(store.overdue(date(2026,12,19))) == 1
    paid=store.mark_paid("INV-1")
    assert paid["status"] == "paid"
    assert store.overdue(date(2026,12,19)) == []

def test_duplicate_and_invalid_values(tmp_path):
    store=InvoiceStore(str(tmp_path/"ledger.db"))
    store.add("A","Client","10","USD","2026-12-20")
    with pytest.raises(Exception): store.add("A","Client","10","USD","2026-12-20")
    with pytest.raises(ValueError): store.add("B","Client","-1","USD","2026-12-20")
