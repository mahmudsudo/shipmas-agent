# Shipmate — the invoice follow-up agent

Shipmate helps independent professionals and small teams keep client invoices from slipping through the cracks. Talk to it in ASI:One: record an invoice, review what is due, see overdue items, and generate a context-aware follow-up message. It stores invoice records in SQLite and performs deterministic date/amount calculations; it does not pretend to send money or email.

## Why it exists
Freelancers lose time chasing payment and often forget which client needs a reminder. Shipmate turns a chat into a small, persistent receivables workflow.

## Chat examples
- "Track invoice INV-104 for Acme, 850 USD, due 2026-12-22"
- "Show my invoices"
- "Show overdue invoices"
- "Draft a reminder for INV-104"
- "Mark INV-104 paid"

## Stack
Python 3.11+, uAgents + Agent Chat Protocol, SQLite, pytest. The primary workflow is designed to run inside ASI:One, without a separate frontend.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m shipmate.agent
```

Set `AGENT_SEED_PHRASE` to a private seed phrase before deploying. Never commit secrets. Set `SHIPMATE_DB` to a persistent disk path in production.

## Agentverse / ASI:One
Deploy the running ACP-compatible uAgent behind a reachable public endpoint, then register it in Agentverse and complete its verification. Add keywords: invoices, freelancer finance, accounts receivable, payment reminders, small business. A live Agentverse listing and successful ASI:One conversation are external release gates and are not claimed by this repository alone.

## Safety
Shipmate is a bookkeeping assistant, not a bank, payment processor, accountant, or legal adviser. It only changes its own local invoice ledger. Review all reminder drafts before sending.

## Development
```bash
pytest -q
```
