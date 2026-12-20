# Shipmate — an invoice follow-up agent that gets hired

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

Shipmate helps freelancers and small teams manage receivables through a conversational Agent Chat Protocol (ACP) workflow. Users can record invoices, list receivables, identify overdue invoices, draft reminders and mark records paid.

## Primary ASI:One workflow
- "Track invoice INV-104 for Acme, 850 USD, due 2026-12-22"
- "Show my invoices"
- "Show overdue invoices"
- "Draft a reminder for INV-104"
- "Mark INV-104 paid"

The agent performs real stateful work in SQLite. Reminder generation is draft-only. It never sends email, initiates payments or verifies a bank transfer.

## Agent identity and public endpoint
- Agent name: `shipmate-invoice-agent`
- uAgent address: `agent1q05rpcpsvla0prgsf32vat0d82x23qa98xu38a2xslp5j3n2emqqgxtmlus`
- Fetch wallet address: `fetch14qp5yxafak4wpa0u6s9kkqh7unp9xvh0wt7nwt`
- Network: Fetch testnet
- Agent Chat Protocol endpoint: https://shipmate-agent.onrender.com/submit
- Public health endpoint: https://shipmate-agent.onrender.com/health

The uAgent identity and its Fetch wallet address are distinct identifiers. The running deployment's identity is derived by the uAgents SDK; do not replace its seed or create a new identity during Agentverse registration.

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
The included Render blueprint uses the free web-service tier for a low-cost hackathon demo. Its SQLite file is ephemeral and can reset when the service spins down or restarts. Keep a demo conversation active while testing. For durable commercial use, change to a paid web-service plan and attach a persistent disk, then set SHIPMATE_DB to a path under that disk. Configure AGENT_SEED_PHRASE as a secret in Render. Render supplies RENDER_EXTERNAL_URL; the agent advertises its HTTPS /submit endpoint from that value. The /health endpoint reports status and the agent address for monitoring.

## Agentverse and ASI:One registration
Shipmate uses the uAgents framework with the Agent Chat Protocol. To connect this existing deployment, use Agentverse's **Connect Agent** flow and select **Chat Protocol**. Supply the existing agent name and the public HTTPS endpoint above, then add discovery keywords such as invoice management, accounts receivable, overdue invoices, payment reminders, bookkeeping, and freelancer operations.

If Agentverse generates a registration script, use the seed phrase belonging to the already-running Render agent and the Agentverse API key from the same Agentverse account. Run the generated script in the environment where that agent identity is available. Never use a newly generated unrelated wallet identity, and never publish either secret in this repository. Keep the endpoint online and use **Evaluate Registration** after connecting.

The agent is intended to be discoverable and directly usable through ASI:One. Test the complete primary workflow in an ASI:One conversation before recording the hackathon demonstration.

## Registration and deployment troubleshooting
The deployment defaults to `AGENT_NETWORK=testnet` and advertises `RENDER_EXTERNAL_URL/submit` (or `AGENT_PUBLIC_URL/submit` if set). This is direct HTTPS endpoint mode, not mailbox mode. The public URL must be reachable. The SDK selects the Almanac network with `network="testnet"`; set `AGENT_NETWORK=mainnet` only if required and after checking funding and registration requirements. Testnet and mainnet identities/registrations differ; verify the competition and ASI:One requirements before submitting.

A successful Almanac API message confirms registration activity but does not by itself prove that Agentverse's endpoint evaluation or ASI:One discoverability is complete. The /health endpoint checks process availability, not registration or mailbox connectivity. If a mailbox is required, configure mailbox mode separately (remove the explicit endpoint) and connect it in Agentverse; do not combine the two modes.

Each chat sender has a separate SQLite ledger, keyed by a hash of the sender address. Existing unscoped local data is not migrated into any sender's ledger. Free Render storage is ephemeral; use a persistent disk for durable data.

## Safety
Shipmate is a bookkeeping assistant, not a bank, payment processor, accountant or legal adviser. It changes only its own invoice ledger. Review reminder drafts before sending. It does not hold funds or access bank credentials.

## Tests
```bash
pytest -q
```
