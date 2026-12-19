"""Small SQLite ledger with deterministic invoice state transitions."""
from __future__ import annotations
import os, sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation

class InvoiceStore:
    def __init__(self, path: str | None = None):
        self.path = path or os.getenv("SHIPMATE_DB", "shipmate.sqlite3")
        self._init()
    def _connect(self):
        db=sqlite3.connect(self.path)
        db.row_factory=sqlite3.Row
        return db
    def _init(self):
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS invoices (
              invoice_id TEXT PRIMARY KEY, client TEXT NOT NULL,
              amount TEXT NOT NULL, currency TEXT NOT NULL,
              due_date TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open',
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
    def add(self, invoice_id: str, client: str, amount: str, currency: str, due_date: str):
        invoice_id, client, currency = invoice_id.strip(), client.strip(), currency.strip().upper()
        if not invoice_id or not client or not currency: raise ValueError("invoice id, client and currency are required")
        try: value=Decimal(amount)
        except InvalidOperation as exc: raise ValueError("amount must be a valid decimal") from exc
        if not value.is_finite() or value <= 0: raise ValueError("amount must be positive")
        date.fromisoformat(due_date)
        with self._connect() as db:
            db.execute("INSERT INTO invoices(invoice_id,client,amount,currency,due_date) VALUES(?,?,?,?,?)",
                       (invoice_id,client,str(value),currency,due_date))
        return self.get(invoice_id)
    def get(self, invoice_id):
        with self._connect() as db: row=db.execute("SELECT * FROM invoices WHERE invoice_id=?",(invoice_id,)).fetchone()
        return dict(row) if row else None
    def list(self, status=None):
        query="SELECT * FROM invoices"; args=()
        if status: query+=" WHERE status=?"; args=(status,)
        query+=" ORDER BY due_date, invoice_id"
        with self._connect() as db: return [dict(r) for r in db.execute(query,args)]
    def overdue(self, today=None):
        today=(today or date.today()).isoformat()
        with self._connect() as db:
            return [dict(r) for r in db.execute("SELECT * FROM invoices WHERE status='open' AND due_date < ? ORDER BY due_date",(today,))]
    def mark_paid(self, invoice_id):
        with self._connect() as db:
            cur=db.execute("UPDATE invoices SET status='paid' WHERE invoice_id=? AND status='open'",(invoice_id,))
            if cur.rowcount != 1: raise ValueError("invoice not found or is not open")
        return self.get(invoice_id)
