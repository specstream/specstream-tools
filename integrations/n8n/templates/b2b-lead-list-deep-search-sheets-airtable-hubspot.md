# Build a sourced B2B lead list from the live web into Google Sheets, Airtable or HubSpot with SpecStream

Template page text for n8n.io. Workflow file: [b2b-lead-list-deep-search-sheets-airtable-hubspot.json](b2b-lead-list-deep-search-sheets-airtable-hubspot.json).

## Submission fields

- **Title:** Build a sourced B2B lead list from the live web into Google Sheets, Airtable or HubSpot with SpecStream
- **Categories:** Lead Generation (Sales), Lead Nurturing. Card icons: n8n Form Trigger, HTTP Request, Switch, Google Sheets, Airtable, HubSpot.
- **Price:** Free.
- **Before submitting (HQ):** run one real request (for example "Dental clinics in Austin, Texas with the owner's email", 15 results, max $5) and paste its find id and 5 real rows into "What you get". The parse, quote, approve and rows calls are the same ones that back the live template n8n.io/workflows/21571.

---

## Template page

Type the leads you want in plain words, such as *dental clinics in Austin with the owner's email* or *Series A fintech startups in Berlin with the CEO*. SpecStream reads the request, prices it, and runs only if the price is within the maximum you typed. Every value comes back with the page it was read from, then goes to Google Sheets, Airtable or HubSpot.

## Who it's for

- Founders and SDRs building outbound lists without a database subscription
- Agencies that build lists for clients and need a source for every value

## How it works

1. **Lead request form**: what to find, how many, the most you will pay, and where to send it.
2. **Read the request** (free) checks the request is clear enough to price; if not, the run stops and shows how it read it.
3. **Get the price** (free) returns the most the list can cost. **Within your maximum?** stops the run if it is above yours.
4. **Approve and start** is the only step that spends, capped at the quoted maximum, with a stable key so a retry never pays twice.
5. The loop checks every 30 seconds, then **Get every row** reads all pages.
6. **Where to send**: Google Sheets and Airtable get every column; HubSpot creates or updates a contact for each row with an email.

## Set up

1. Create a SpecStream key at specstream.ai and add it as one **Bearer Auth** credential on the SpecStream HTTP nodes.
2. Connect only the destination you use. For Airtable, create the table's columns first or use Sheets.
3. Activate the workflow and open the form URL.

## Price

Reading and pricing are free. 5¢, 15¢ or $1 per delivered row depending on what the row needs, plus 5¢ for a person's email. Duplicates and rows a page contradicts are free.
