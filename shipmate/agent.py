"""ACP chat agent for a small-business invoice follow-up workflow."""
from __future__ import annotations

import os
import re
from datetime import datetime
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

from shipmate import ledger

INVOICE_RE = re.compile(
    r"track invoice\s+(?P<id>[A-Za-z0-9_-]+)\s+for\s+(?P<client>.+?),\s*"
    r"(?P<amount>[0-9]+(?:\.[0-9]{1,2})?)\s+(?P<currency>[A-Za-z]{3}),\s*"
    r"due\s+(?P<due>\d{4}-\d{2}-\d{2})",
    re.IGNORECASE,
)
ID_RE = re.compile(r"\b(?:for\s+|invoice\s+|mark\s+)([A-Za-z][A-Za-z0-9_-]{1,30})\b", re.I)


def text_message(text: str, end_session: bool = False) -> ChatMessage:
    content = [TextContent(type="text", text=text)]
    if end_session:
        content.append(EndSessionContent(type="end-session"))
    return ChatMessage(timestamp=datetime.utcnow(), msg_id=uuid4(), content=content)


def money(row: dict) -> str:
    return f"{row['currency']} {row['amount']:,.2f}"


def handle_request(raw: str) -> str:
    message = raw.strip()
    lower = message.lower()
    try:
        match = INVOICE_RE.search(message)
        if match:
            row = ledger.add_invoice(
                match.group("id"), match.group("client").strip(),
                float(match.group("amount")), match.group("currency"),
                match.group("due"),
            )
            return (
                f"Recorded invoice {row['invoice_id']} for {row['client']}: "
                f"{money(row)}, due {row['due_date']}. "
                "I will include it in your receivables list. No payment was sent."
            )

        if "overdue" in lower:
            rows = ledger.overdue_invoices()
            if not rows:
                return "You have no overdue open invoices in the ledger."
            return "Overdue invoices:\n" + "\n".join(
                f"- {r['invoice_id']} · {r['client']} · {money(r)} · due {r['due_date']}"
                for r in rows
            )

        if any(term in lower for term in ("show my invoices", "list invoices", "show invoices", "receivables")):
            rows = ledger.list_invoices()
            if not rows:
                return "Your invoice ledger is empty. Add one with: Track invoice INV-104 for Acme, 850 USD, due 2026-12-22."
            return "Your invoices:\n" + "\n".join(
                f"- {r['invoice_id']} · {r['client']} · {money(r)} · due {r['due_date']} · {r['status']}"
                for r in rows
            )

        if "mark" in lower and "paid" in lower:
            ids = ID_RE.findall(message)
            invoice_id = ids[-1] if ids else ""
            row = ledger.mark_paid(invoice_id) if invoice_id else None
            if not row:
                return "I couldn't find that invoice. Give me its exact invoice ID, e.g. INV-104."
            return f"Marked {row['invoice_id']} as paid in your local ledger. I did not initiate or verify a bank transfer."

        if "draft" in lower and ("reminder" in lower or "follow" in lower):
            ids = ID_RE.findall(message)
            invoice_id = ids[-1] if ids else ""
            row = ledger.get_invoice(invoice_id) if invoice_id else None
            if not row:
                return "I couldn't find that invoice. Give me its exact invoice ID, e.g. INV-104."
            if row["status"] == "paid":
                return f"{row['invoice_id']} is marked paid; I won't draft a payment chase for it."
            return (
                f"Suggested reminder for {row['client']} about {row['invoice_id']} "
                f"({money(row)}, due {row['due_date']}):\n\n"
                f"Hi {row['client']},\n\nI hope you're well. Just a friendly follow-up "
                f"on invoice {row['invoice_id']} for {money(row)}, due {row['due_date']}. "
                "Could you let me know when we can expect payment? Please tell me if "
                "you need the invoice resent.\n\nThank you."
            )

        return (
            "I can manage a simple invoice follow-up ledger. Try: "
            "'Track invoice INV-104 for Acme, 850 USD, due 2026-12-22', "
            "'Show my invoices', 'Show overdue invoices', "
            "'Draft a reminder for INV-104', or 'Mark INV-104 paid'."
        )
    except ValueError as exc:
        return f"I couldn't record that invoice: {exc}"
    except Exception as exc:
        # Keep protocol responses useful without leaking stack traces or database details.
        return f"That operation could not be completed ({type(exc).__name__}). Please check the invoice details and try again."


port = int(os.getenv("PORT", os.getenv("AGENT_PORT", "8000")))
public_url = os.getenv("AGENT_PUBLIC_URL") or os.getenv("RENDER_EXTERNAL_URL")
agent_endpoint = f"{public_url.rstrip('/')}/submit" if public_url else f"http://127.0.0.1:{port}/submit"

agent = Agent(
    name="shipmate-invoice-agent",
    seed=os.getenv("AGENT_SEED_PHRASE"),
    port=port,
    endpoint=[agent_endpoint],
)
chat = Protocol(spec=chat_protocol_spec)


@chat.on_message(ChatMessage)
async def on_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(
        sender,
        ChatAcknowledgement(timestamp=datetime.now(), acknowledged_msg_id=msg.msg_id),
    )
    incoming = msg.text()
    if not incoming:
        return
    ctx.logger.info("Received invoice workflow request")
    await ctx.send(sender, text_message(handle_request(incoming)))


@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    return


agent.include(chat, publish_manifest=True)


if __name__ == "__main__":
    ledger.init_db()
    agent.run()
