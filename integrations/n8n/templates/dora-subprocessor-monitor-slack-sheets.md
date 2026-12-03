# Monitor your ICT vendors' subprocessors for the EU DORA register with SpecStream, Slack and Google Sheets

Template page text for n8n.io. Workflow file: [dora-subprocessor-monitor-slack-sheets.json](dora-subprocessor-monitor-slack-sheets.json).

## Submission fields

- **Title:** Monitor your ICT vendors' subprocessors for the EU DORA register with SpecStream, Slack and Google Sheets
- **Categories:** Compliance (Other), Document Ops. Card icons: Schedule Trigger, Google Sheets, HTTP Request, Code, Slack.
- **Price:** Free.
- **Before submitting (HQ):** run once with a real key on stripe.com and datadoghq.com and paste the real Slack message into "What a week looks like". The API key used for this build had no link graph or DORA permission, so no live run backs this page yet.

---

## Template page

Under DORA (EU 2022/2554) every EU financial entity keeps a Register of Information on its ICT providers, and templates **B_05.01 and B_05.02** (EU 2024/2956) ask for the providers' own subcontractors: legal name, LEI, country, what they do. Vendors change those lists without telling you.

This workflow reads each vendor's published subprocessor list every Monday, adds **new** subprocessors to your register sheet in the B_05 columns, with each **GLEIF LEI**, and posts one Slack message with only what changed.

## Who it's for

- Compliance and third party risk teams at EU banks, insurers, payment, e-money and crypto firms
- Consultants who maintain DORA registers for several clients

## What you get per subprocessor

provider domain, provider legal name, provider LEI, provider country, ultimate parent LEI, subcontracting rank, subprocessor name, subprocessor domain, **subprocessor LEI**, processing countries, service scope, source URL, last verified time, and the date this workflow first saw it.

## How it works

1. **Your vendors** lists vendor domains (stripe.com, datadoghq.com...).
2. **Read the register** loads what your sheet already holds.
3. **Read the vendor's register** calls `GET /v1/data/dora/subprocessors?domain=` once per vendor.
4. **Keep new subprocessors** drops anything already in the sheet. A vendor with no tracked list (404 `domain_not_found`) is skipped and not charged. Any other error stops the run with the API's message.
5. New rows go to the sheet and to one Slack message. A quiet week posts nothing.

## Set up

1. Create a SpecStream key at specstream.ai and add it as a **Bearer Auth** credential on **Read the vendor's register**.
2. Point both Google Sheets nodes at the same empty sheet (the first run fills it) and pick a Slack channel.

## Price

$0.05 per vendor found. Vendors with no published list cost nothing.
