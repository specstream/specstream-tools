# Track domain authority and find backlink gaps against competitors weekly with SpecStream and Google Sheets

Template page text for n8n.io. Workflow file: [seo-domain-authority-backlink-gap-audit-sheets.json](seo-domain-authority-backlink-gap-audit-sheets.json).

## Submission fields

- **Title:** Track domain authority and find backlink gaps against competitors weekly with SpecStream and Google Sheets
- **Categories:** SEO (Marketing), Market Research. Card icons: Schedule Trigger, HTTP Request, Code, Google Sheets.
- **Price:** Free.
- **Before submitting (HQ):** run once with a real key (for example linear.app against asana.com and monday.com) and paste the top 5 real link gap rows into "What you get". The API key used for this build had no link graph permission, so no live run backs this page yet.

---

## Template page

Every Monday this workflow scores your site and up to 9 competitors from SpecStream's own link graph of **223.9M scored domains**, and writes two tabs:

- **Authority log**: domain authority (0 to 100), global rank, referring domains and outbound hosts for each site, one row per site per week.
- **Link gap**: the strongest sites that link to your competitors but not to you, ranked by how many competitors they link to, then by their authority. That is your outreach list.

## Who it's for

- SEO leads and content teams who want a weekly authority trend without a seat license
- Agencies reporting on several clients (one copy per client)

## How it works

1. **Your sites**: your domain, your competitors, how many gap rows to keep.
2. **Authority for every site**: one `GET /v1/authority?domains=a,b,c` call for all sites.
3. **Referring domains per site**: `GET /v1/backlinks?target=` for each site, the top 100 referring domains by authority.
4. **Find the link gap** keeps the sites that link to a competitor and not to you.

## Set up

1. Create a SpecStream key at specstream.ai and add it as a **Bearer Auth** credential on both SpecStream HTTP nodes.
2. Fill in **Your sites**.
3. Pick a sheet and tab in **Add to Authority log** and **Add to Link gap**.

## Price per run

$0.0005 for the authority call (your site and up to 9 competitors) plus $0.004 per site for its referring domains. Six sites cost under 3 cents a week.
