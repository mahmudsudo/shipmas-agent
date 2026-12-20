"""Agent Chat Protocol invoice follow-up agent for freelancers and small teams."""
from __future__ import annotations
import os, re, sqlite3
from datetime import datetime, timezone
from uuid import uuid4
from uagents import Agent, Context, Model, Protocol
from uagents_core.contrib.protocols.chat import ChatAcknowledgement, ChatMessage, EndSessionContent, TextContent, chat_protocol_spec
from shipmate import ledger

INVOICE_RE = re.compile(r"track invoice\s+(?P<id>[A-Za-z0-9_-]+)\s+for\s+(?P<client>.+?),\s*(?P<amount>[0-9]+(?:\.[0-9]{1,2})?)\s+(?P<currency>[A-Za-z]{3}),\s*due\s+(?P<due>\d{4}-\d{2}-\d{2})", re.I)
ID_RE = re.compile(r"\b(?:for\s+|invoice\s+|mark\s+)([A-Za-z][A-Za-z0-9_-]{1,30})\b", re.I)

def text_message(text: str, end_session: bool = False) -> ChatMessage:
    content = [TextContent(type="text", text=text)]
    if end_session: content.append(EndSessionContent(type="end-session"))
    return ChatMessage(timestamp=datetime.now(timezone.utc), msg_id=uuid4(), content=content)

def money(row: dict) -> str:
    return f"{row['currency']} {float(row['amount']):,.2f}"

def handle_request(raw: str) -> str:
    message, lower = raw.strip(), raw.strip().lower()
    try:
        match = INVOICE_RE.search(message)
        if match:
            row = ledger.add_invoice(match.group("id"), match.group("client").strip(), float(match.group("amount")), match.group("currency"), match.group("due"))
            return f"Recorded invoice {row['invoice_id']} for {row['client']}: {money(row)}, due {row['due_date']}. No payment was sent."
        if "overdue" in lower:
            rows = ledger.overdue_invoices()
            return "Overdue invoices:\n" + "\n".join(f"- {r['invoice_id']} · {r['client']} · {money(r)} · due {r['due_date']}" for r in rows) if rows else "You have no overdue open invoices."
        if any(term in lower for term in ("show my invoices", "list invoices", "show invoices", "receivables")):
            rows = ledger.list_invoices()
            return "Your invoices:\n" + "\n".join(f"- {r['invoice_id']} · {r['client']} · {money(r)} · due {r['due_date']} · {r['status']}" for r in rows) if rows else "Your invoice ledger is empty. Try: Track invoice INV-104 for Acme, 850 USD, due 2026-12-22."
        if "mark" in lower and "paid" in lower:
            ids = ID_RE.findall(message); invoice_id = ids[-1] if ids else ""
            existing = ledger.get_invoice(invoice_id) if invoice_id else None
            if not existing: return "I couldn't find that invoice. Give me its exact invoice ID, e.g. INV-104."
            if existing["status"] == "paid": return f"{existing['invoice_id']} is already marked paid in your ledger."
            row = ledger.mark_paid(invoice_id)
            return f"Marked {row['invoice_id']} as paid in your local ledger. I did not initiate or verify a bank transfer."
        if "draft" in lower and ("reminder" in lower or "follow" in lower):
            ids = ID_RE.findall(message); invoice_id = ids[-1] if ids else ""
            row = ledger.get_invoice(invoice_id) if invoice_id else None
            if not row: return "I couldn't find that invoice. Give me its exact invoice ID, e.g. INV-104."
            if row["status"] == "paid": return f"{row['invoice_id']} is marked paid; I won't draft a payment chase for it."
            return (f"Suggested reminder for {row['client']} about {row['invoice_id']} ({money(row)}, due {row['due_date']}):\n\n"
                    f"Hi {row['client']},\n\nI hope you're well. Just a friendly follow-up on invoice {row['invoice_id']} for {money(row)}, due {row['due_date']}. "
                    "Could you let me know when we can expect payment? Please tell me if you need the invoice resent.\n\nThank you.")
        return ("I manage a simple invoice follow-up ledger. Try: 'Track invoice INV-104 for Acme, 850 USD, due 2026-12-22', "
                "'Show my invoices', 'Show overdue invoices', 'Draft a reminder for INV-104', or 'Mark INV-104 paid'.")
    except ValueError as exc:
        return f"I couldn't complete that request: {exc}"
    except sqlite3.IntegrityError:
        return "That invoice ID already exists. Use a unique ID or list your invoices first."
    except Exception as exc:
        return f"That operation could not be completed ({type(exc).__name__}). Check the invoice details and try again."

port = int(os.getenv("PORT", os.getenv("AGENT_PORT", "8000")))
public_url = os.getenv("AGENT_PUBLIC_URL") or os.getenv("RENDER_EXTERNAL_URL")
seed_phrase = os.getenv("AGENT_SEED_PHRASE")
if public_url and not seed_phrase:
    raise RuntimeError("Set AGENT_SEED_PHRASE as a private Render environment secret before public deployment.")
endpoint = [f"{public_url.rstrip('/')}/submit"] if public_url else [f"http://127.0.0.1:{port}/submit"]
# Direct HTTPS endpoint mode: do not also request a mailbox, since uAgents
# prioritizes explicit endpoints over mailbox configuration.
# uAgents 0.27 selects the Almanac network with network="testnet".
network = os.getenv("AGENT_NETWORK", "testnet").strip().lower()
if network not in {"testnet", "mainnet"}:
    raise RuntimeError("AGENT_NETWORK must be testnet or mainnet")
agent = Agent(name="shipmate-invoice-agent", seed=seed_phrase or "shipmate-local-development-only",
              port=port, endpoint=endpoint, network=network,
              publish_agent_details=True)
chat = Protocol(spec=chat_protocol_spec)

@chat.on_message(ChatMessage)
async def on_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
    incoming = msg.text()
    if incoming:
        ctx.logger.info("Received invoice workflow request")
        with ledger.sender_scope(sender):
            response = handle_request(incoming)
        await ctx.send(sender, text_message(response, end_session=True))

@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    return

class HealthResponse(Model):
    status: str
    agent_address: str


class ServiceInfoResponse(Model):
    service: str
    status: str
    agent_address: str
    health_endpoint: str
    protocol: str
    description: str


@agent.on_rest_get("/", ServiceInfoResponse, allowed_networks=["0.0.0.0/0", "::/0"])
async def service_info(ctx: Context) -> ServiceInfoResponse:
    return ServiceInfoResponse(
        service="Shipmate Invoice Follow-up Agent",
        status="ok",
        agent_address=ctx.agent.address,
        health_endpoint="/health",
        protocol="Agent Chat Protocol",
        description=(
            "Send an Agent Chat Protocol message to track invoices, list invoices, "
            "view overdue invoices, draft payment reminders, or mark invoices paid "
            "in the local ledger. No payments or emails are sent."
        ),
    )


@agent.on_rest_get("/health", HealthResponse, allowed_networks=["0.0.0.0/0", "::/0"])
async def health(ctx: Context) -> HealthResponse:
    return HealthResponse(status="ok", agent_address=ctx.agent.address)


@agent.on_event("startup")
async def log_public_wallet(ctx: Context):
    ctx.logger.info("Shipmate Fetch wallet: %s", agent.wallet.address())


agent.include(chat, publish_manifest=True)

if __name__ == "__main__":
    ledger.init_db()
    agent.run()
