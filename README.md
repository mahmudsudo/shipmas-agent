# Shipmate — an invoice follow-up agent that gets hired

Shipmate helps freelancers and small teams manage receivables through a conversational Agent Chat Protocol (ACP) workflow. Users can record invoices, list receivables, identify overdue invoices, draft reminders and mark records paid.

## Primary ASI:One workflow
- "Track invoice INV-104 for Acme, 850 USD, due 2026-12-22"
- "Show my invoices"
- "Show overdue invoices"
- "Draft a reminder for INV-104"
- "Mark INV-104 paid"

The agent performs real stateful work in SQLite. Reminder generation is draft-only. It never sends email, initiates payments or verifies a bank transfer.

## Agent identity
- Agent name: `shipmate-invoice-agent`
- Agent address: populate from the running deployment logs after configuring the persistent seed; the address is deterministic for that seed.

## Stack
Python 3.11+, uAgents, Agent Chat Protocol, SQLite and pytest.

## Local run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export AGENT_SEED_PHRASE="replace-with-a-private-random-seed"
export SHIPMATE_DB=./data/shipmate.sqlite3
python -m shipmate.agent
```
Set AGENT_SEED_PHRASE to a private seed before public deployment. Never commit the seed. Set SHIPMATE_DB to a persistent disk path.

## Production dependencies
The container installs only the runtime dependencies from `requirements.txt`; pytest is isolated in `requirements-dev.txt`.

## Deploy
The included Render blueprint uses the free web-service tier for a low-cost hackathon demo. Its SQLite file is ephemeral and can reset when the service spins down or restarts. Keep a demo conversation active while testing. For durable commercial use, change to a paid web-service plan and attach a persistent disk, then set SHIPMATE_DB to a path under that disk. Configure AGENT_SEED_PHRASE as a secret in Render. Render supplies RENDER_EXTERNAL_URL; the agent advertises its HTTPS /submit endpoint from that value. The /health endpoint reports status and the agent address for monitoring. Deploy, then use the Agentverse developer dashboard to register/publish the running agent under Innovation Lab. Verify the published manifest and make it discoverable in ASI:One.

## Registration and deployment troubleshooting
The deployment defaults to `AGENT_NETWORK=testnet` and advertises `RENDER_EXTERNAL_URL/submit` (or `AGENT_PUBLIC_URL/submit` if set). This is direct HTTPS endpoint mode, not mailbox mode. The public URL must be reachable. The SDK uses `test=True` for testnet. Set `AGENT_NETWORK=mainnet` only if required and after checking funding and registration requirements. Testnet and mainnet identities/registrations differ; verify the competition and ASI:One requirements before submitting.

A successful Almanac API message does not by itself confirm on-chain registration. Check the logs and Agentverse directory. The Inspector URL may contain localhost; for a remote agent use the public endpoint or the documented port-forwarding workflow. If a mailbox is required, configure mailbox mode separately (remove the explicit endpoint) and connect it in Agentverse; do not combine the two modes.

Each chat sender has a separate SQLite ledger, keyed by a hash of the sender address. Existing unscoped local data is not migrated into any sender's ledger. Free Render storage is ephemeral; use a persistent disk for durable data. The health endpoint checks process availability, not registration or mailbox connectivity.

Agentverse registration, ASI:One discoverability and the in-chat demonstration are external account actions; repository code alone does not prove those steps are complete.

## Safety
Shipmate is a bookkeeping assistant, not a bank, payment processor, accountant or legal adviser. It changes only its own invoice ledger. Review reminder drafts before sending. It does not hold funds or access bank credentials.

## Tests
```bash
pytest -q
```
