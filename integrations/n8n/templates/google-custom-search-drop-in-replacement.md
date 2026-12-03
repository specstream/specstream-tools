# Replace the Google Custom Search JSON API before January 1, 2027 with SpecStream

Template page text for n8n.io. Workflow file: [google-custom-search-drop-in-replacement.json](google-custom-search-drop-in-replacement.json).

## Submission fields

- **Title:** Replace the Google Custom Search JSON API before January 1, 2027 with SpecStream
- **Categories:** Market Research (Marketing), Engineering (Development). Card icons come from the nodes: Manual Trigger, HTTP Request, Code, Google Sheets.
- **Price:** Free.
- **Description:** everything under "Template page" below, pasted as Markdown.
- **Before submitting (HQ):** run it once in n8n with a real key and paste two real result rows into "What you get" (n8n reviewers ask for a tested template; the rows below are the reply's shape, not a run).

---

## Template page

Google stops serving the Custom Search JSON API to existing customers on **January 1, 2027**. Every n8n workflow that calls `https://www.googleapis.com/customsearch/v1` stops that day.

This template shows the fix: the same request, sent to `https://api.specstream.ai/customsearch/v1`. Same parameters, same reply (`items[].title`, `link`, `displayLink`, `snippet`, `queries.nextPage`), so the rest of your workflow keeps working.

## Who it's for

- Teams with n8n workflows built on Google Programmable Search (rank checks, brand monitoring, lead research, RAG retrieval)
- Agencies that maintain those workflows for clients

## How it works

1. **Your search** holds `q`, `num` (1 to 10), how many `pages` to fetch, `gl` and `hl`.
2. **Custom Search on SpecStream** sends Google's request to the new host. Pagination follows `queries.nextPage[0].startIndex`, exactly as a Google client does.
3. **One row per result** turns each page into rows: position, title, link, displayLink, snippet.
4. **Save results** appends them to Google Sheets. Swap it for any node your old workflow used.

## Set up

1. Create a SpecStream key at specstream.ai (Agents and API keys).
2. On **Custom Search on SpecStream** choose **Query Auth**, Name `key`, Value your SpecStream key. It is the same place your Google key went.
3. Pick a sheet in **Save results** and click **Test workflow**.

## Moving an existing workflow

In each HTTP Request node that calls Google, change the host `www.googleapis.com` to `api.specstream.ai` and the `key`. `cx` can stay (it is ignored). Supported: `q`, `num`, `start`, `gl`, `hl`, `lr`, `cr`, `safe`, `sort=date`, `siteSearch`, `dateRestrict`, `searchType=image`. Errors come back in Google's error format.

## Price

$1 per 1,000 searches of up to 10 results (the fast tier; a Custom Search call returns ranked results, not an AI answer).
