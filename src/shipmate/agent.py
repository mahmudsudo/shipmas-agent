"""ACP invoice assistant entrypoint.

This agent exposes a deliberately narrow text command protocol. It never sends
payments or messages; reminder generation is a draft-only operation.
"""
from __future__ import annotations
import os
from datetime import date
from decimal import Decimal
from uagents import Agent, Context, Model
from .store import InvoiceStore

class ChatRequest(Model):
    text: str

class ChatReply(Model):
    text: str

store = InvoiceStore()
agent = Agent(
    name="shipmate-invoice-assistant",
    seed=os.getenv("AGENT_SEED_PHRASE", "shipmate-local-development-seed-change-before-deploy"),
    port=int(os.getenv("PORT", "8000")),
    endpoint=os.getenv("AGENT_ENDPOINT", "http://127.0.0.1:8000/submit"),
)

def handle(text: str) -> str:
    parts=text.strip().split()
    if not parts: return "Try: help"
    command=parts[0].lower()
    if command == "help":
        return ("Commands: add <id> | <client> | <amount> | <currency> | <YYYY-MM-DD>; "
                "list; overdue; paid <id>; remind <id>")
    if command == "list":
        rows=store.list()
        return "\n".join(f'{r["invoice_id"]}: {r["client"]} {r["amount"]} {r["currency"]} due {r["due_date"]} [{r["status"]}]' for r in rows) or "No invoices recorded."
    if command == "overdue":
        rows=store.overdue()
        return "\n".join(f'{r["invoice_id"]}: {r["client"]} {r["amount"]} {r["currency"]} (due {r["due_date"]})' for r in rows) or "No overdue invoices."
    if command == "paid" and len(parts)==2:
        row=store.mark_paid(parts[1]); return f'{row["invoice_id"]} marked paid.'
    if command == "remind" and len(parts)==2:
        row=store.get(parts[1])
        if not row: return "Invoice not found."
        return (f'DRAFT ONLY — To: {row["client"]}\nSubject: Follow-up: invoice {row["invoice_id"]}\n'
                f'Hello {row["client"]}, just a friendly follow-up on invoice {row["invoice_id"]} '
                f'for {row["amount"]} {row["currency"]}, due {row["due_date"]}. '
                'Please let me know if you need another copy. Thank you.')
    if command == "add":
        fields=text.partition(" ")[2].split("|")
        if len(fields)!=5: return "Use: add <id> | <client> | <amount> | <currency> | <YYYY-MM-DD>"
        row=store.add(*(f.strip() for f in fields))
        return f'Added {row["invoice_id"]} for {row["client"]}; due {row["due_date"]}.'
    return "I couldn't parse that. Send 'help' for supported commands."

@agent.on_message(model=ChatRequest)
async def on_chat(ctx: Context, sender: str, msg: ChatRequest):
    try:
        reply=handle(msg.text)
    except (ValueError, KeyError) as exc:
        reply=f"Could not complete request: {exc}"
    await ctx.send(sender, ChatReply(text=reply))

if __name__ == "__main__":
    agent.run()
