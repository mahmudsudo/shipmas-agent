# Shipmate live demo script (90–120 seconds)

Record the actual Agentverse/ASI:One experience after mailbox activation and deployment. Do not substitute a terminal-only video.

## Sequence

**0:00–0:12 — Problem**
"Freelancers often lose track of unpaid invoices and spend time writing repetitive follow-ups. Shipmate turns those receivables tasks into a conversational workflow."

**0:12–0:32 — Create a real invoice record**
In ASI:One, ask: "Track invoice INV-DEMO-01 for Acme, 850 USD, due 2026-12-22."
Show the agent's confirmation and explain that the record is stored in its SQLite ledger.

**0:32–0:48 — Inspect receivables**
Ask: "Show my invoices."
Then ask: "Show overdue invoices."
Explain that the agent reads the stored ledger and evaluates due dates.

**0:48–1:08 — Draft the follow-up**
Ask: "Draft a reminder for INV-DEMO-01."
Show the polite reminder text. Explain that the agent creates a draft; it does not send email.

**1:08–1:25 — Record payment status**
Ask: "Mark INV-DEMO-01 paid."
Then ask: "Show my invoices." Show the updated status and explain that this records a manual ledger update; it does not initiate or verify a bank transfer.

**1:25–1:40 — Close**
"Shipmate is a working ACP agent with real stateful invoice tools, not just a chatbot. The public code, tests and deployment checklist are available on GitHub."

## Recording checklist
- Agentverse mailbox is enabled and ASI:One can find the agent.
- Use the deployed agent, not a local mock.
- Keep the agent warm; free Render services can take about a minute to wake.
- Use demo-only client and invoice details.
- Do not show the private seed phrase or other credentials.
- Show one complete invoice lifecycle.
- Confirm the 2/2/1 feedback gate is unlocked in the event app before submitting.
