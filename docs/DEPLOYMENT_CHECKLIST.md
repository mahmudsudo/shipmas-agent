# Shipmate deployment checklist

## Render

1. In Render, create a new Blueprint and connect https://github.com/mahmudsudo/shipmas-agent.
2. Select the repository's render.yaml.
3. Set AGENT_SEED_PHRASE as a private environment secret. Generate a fresh random value locally; never commit it or paste it into a public issue.
4. The free blueprint stores SQLite at /tmp/shipmate.sqlite3. This is suitable only for a short demo: free Render services sleep after 15 minutes without inbound traffic, can take about a minute to wake, and lose local SQLite data on restart or spin-down. That can interrupt the Agentverse mailbox connection. For a reliable judging/demo endpoint, upgrade to a paid compute plan (currently from $7/month), attach a persistent disk (currently $0.25/GB/month), and set SHIPMATE_DB=/var/data/shipmate.sqlite3.
5. Deploy the service and copy its HTTPS URL. Render checks /health, which returns the running agent address.
6. Confirm the service is running and that its public Agent endpoint is advertised as https://YOUR-SERVICE.onrender.com/submit.

## Agentverse and ASI:One

1. Open the Agentverse developer dashboard and register/publish the deployed uAgent.
2. Open the running agent's Inspector, choose Connect, and enable the Agentverse Mailbox. The agent is configured with mailbox=True and publish_agent_details=True for ASI:One compatibility.
3. Ensure its published manifest advertises the Agent Chat Protocol.
4. Use this Agentverse description: “Shipmate is an invoice follow-up agent for freelancers and small teams. It records invoices, lists receivables, identifies overdue invoices, drafts polite payment reminders, and records manual paid status. It never initiates or verifies bank transfers.”
5. Set the agent category to Innovation Lab.
6. Add discovery terms: invoice follow-up, freelancer finance, accounts receivable, overdue invoices, payment reminders, small business.
7. Search for Shipmate in ASI:One and run the workflow below.

## Acceptance test inside ASI:One

- Track invoice INV-TEST-01 for Acme, 850 USD, due 2026-12-22.
- Show my invoices.
- Draft a reminder for INV-TEST-01.
- Mark INV-TEST-01 paid.
- Show overdue invoices.

The agent should preserve the invoice record between separate messages and return a clear confirmation for each state change. It must not claim that a bank transfer or email was sent.

## Submission evidence

Capture a video showing the primary invoice workflow inside ASI:One, not merely a local terminal or separate frontend. Include the public GitHub repository and a concise explanation of the real-world job the agent performs.

## External actions still required

Render deployment, seed configuration, Agentverse publication, ASI:One discoverability and video capture require the owner's account/session. The code repository does not claim these actions have already happened.
