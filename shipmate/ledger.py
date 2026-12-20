"""Persistent invoice ledger and deterministic workflow operations."""
from __future__ import annotations

import os
from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
import math
import re
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any

DB_PATH = os.getenv("SHIPMATE_DB", "./data/shipmate.sqlite3")
_tenant: ContextVar[str | None] = ContextVar("shipmate_tenant", default=None)

@contextmanager
def sender_scope(sender: str):
    if not sender:
        raise ValueError("Sender is required.")
    token = _tenant.set(hashlib.sha256(sender.encode("utf-8")).hexdigest())
    try:
        yield
    finally:
        _tenant.reset(token)


def _connect() -> sqlite3.Connection:
    path = Path(DB_PATH)
    if _tenant.get():
        path = path.parent / (path.stem + "-" + _tenant.get() + path.suffix)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id TEXT PRIMARY KEY,
                client TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                currency TEXT NOT NULL,
                due_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'open'
                    CHECK(status IN ('open', 'paid')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                paid_at TEXT
            )
        """)


def add_invoice(invoice_id: str, client: str, amount: float,
                currency: str, due_date: str) -> dict[str, Any]:
    invoice_id = invoice_id.strip().upper()
    currency = currency.strip().upper()
    if not invoice_id or not client.strip():
        raise ValueError("Invoice ID and client are required.")
    if not re.fullmatch(r"[A-Z0-9_-]{2,32}", invoice_id):
        raise ValueError("Invoice ID must be 2–32 letters, digits, hyphens or underscores.")
    if not re.fullmatch(r"[A-Z]{3}", currency):
        raise ValueError("Currency must be a three-letter code.")
    if not math.isfinite(amount) or round(amount, 2) <= 0:
        raise ValueError("Amount must be finite and at least one cent after rounding.")
    date.fromisoformat(due_date)
    init_db()
    with _connect() as conn:
        conn.execute(
            """INSERT INTO invoices(invoice_id, client, amount, currency, due_date)
               VALUES (?, ?, ?, ?, ?)""",
            (invoice_id, client.strip(), round(float(amount), 2),
             currency, due_date),
        )
        row = conn.execute(
            "SELECT * FROM invoices WHERE invoice_id = ?",
            (invoice_id,),
        ).fetchone()
        return dict(row)


def list_invoices(status: str | None = None) -> list[dict[str, Any]]:
    init_db()
    query = "SELECT * FROM invoices"
    args: tuple[Any, ...] = ()
    if status:
        query += " WHERE status = ?"
        args = (status,)
    query += " ORDER BY due_date ASC, invoice_id ASC"
    with _connect() as conn:
        return [dict(row) for row in conn.execute(query, args).fetchall()]


def get_invoice(invoice_id: str) -> dict[str, Any] | None:
    init_db()
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM invoices WHERE invoice_id = ?",
            (invoice_id.strip().upper(),),
        ).fetchone()
        return dict(row) if row else None


def mark_paid(invoice_id: str) -> dict[str, Any] | None:
    init_db()
    with _connect() as conn:
        conn.execute(
            """UPDATE invoices SET status='paid', paid_at=CURRENT_TIMESTAMP
               WHERE invoice_id = ? AND status = 'open'""",
            (invoice_id.strip().upper(),),
        )
    return get_invoice(invoice_id)


def overdue_invoices(as_of: date | None = None) -> list[dict[str, Any]]:
    today = (as_of or date.today()).isoformat()
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            """SELECT * FROM invoices
               WHERE status='open' AND due_date < ?
               ORDER BY due_date ASC""",
            (today,),
        ).fetchall()
        return [dict(row) for row in rows]
