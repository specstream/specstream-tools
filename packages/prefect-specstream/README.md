# prefect-specstream

[SpecStream](https://specstream.ai) is the live web data engine for teams and agents. One platform to build, search, extract, enrich, map, and monitor data across the entire web.

Ask for any dataset in plain words, and SpecStream builds it from the entire live web: every match found, extracted and enriched into structured records, then monitored for change. It runs through the API and MCP, and inside Sheets, CRMs, Slack, n8n, Zapier and the other tools teams already use.

Source URL and read time on every value.

This package gives Prefect flows a research report flow, tasks and a credentials block:

1. `web_search`: the Search API, `POST /v1/web-search`, $5 per 1,000 searches of up to 10 results, or $1 per 1,000 on the fast tier (`speed="fast"`).
2. `extract_pages`: the Extract API, `POST /v1/extract` (web pages, PDF, Word, Excel), $0.80 per 1,000 pages. A page with no text is not charged.
3. `research_report`: a flow that researches a question on the live web and returns a written report in Markdown, with the page behind each cited sentence (`POST /v1/research`). A report costs $0.10 (`quick`), $0.30 (`standard`) or $1.00 (`deep`), charged once, when it is delivered.
4. `SpecStreamCredentials`: a Prefect block that holds the API key.

## Install

```bash
pip install prefect-specstream
prefect block register -m prefect_specstream
```

A free account comes with $2 of credit, enough for 2,000 fast searches or 2,500 pages, and needs no card: [specstream.ai](https://specstream.ai/signup). Create a key under Agents & API in your SpecStream workspace.

## Moving off Google Custom Search

Google ends its Custom Search JSON API for existing customers on January 1, 2027. SpecStream answers the same call in Google's shape, so the move is one line: change the base address from `https://www.googleapis.com` to `https://api.specstream.ai`.

```bash
curl "https://api.specstream.ai/customsearch/v1?key=$SPECSTREAM_API_KEY&q=open+source+vector+databases&num=10"
```

`items[].title`, `link`, `snippet` and `displayLink` come back as before. `cx` is accepted and not needed. Each call runs on the fast tier at $1 per 1,000, against Google's $5 per 1,000, and the Extract API reads the pages at $0.80 per 1,000. Guide: [specstream.ai/migrate/google-cse](https://specstream.ai/migrate/google-cse).

## Link graph and EU DORA data on the same key

The same API key reads SpecStream's own link graph and its EU DORA register data, from the same balance.

```bash
curl -H "Authorization: Bearer $SPECSTREAM_API_KEY" "https://api.specstream.ai/v1/authority?domains=stripe.com,notion.com"
curl -H "Authorization: Bearer $SPECSTREAM_API_KEY" "https://api.specstream.ai/v1/backlinks?target=stripe.com&mode=domains"
curl -H "Authorization: Bearer $SPECSTREAM_API_KEY" "https://api.specstream.ai/v1/data/dora/subprocessors?domain=stripe.com&format=json"
```

`/v1/authority` gives the authority score (0 to 100), estimated global rank, referring domains and outbound hosts of up to 100 domains in one call: $0.50 per 1,000 calls of 1 to 10 domains, $2 per 1,000 calls of 11 to 100. `/v1/backlinks` lists the referring domains or linking pages of a site, inbound or outbound, $4 per 1,000 calls. Both answer from SpecStream's own web index with no live crawl. `/v1/data/dora/subprocessors` returns a vendor's sub-processors as EU DORA Register of Information rows (`B_05.01` and `B_05.02`) with GLEIF LEIs, $0.05 a lookup; `format=roi_csv` gives the register file.

More from the same engine: the [sub-processor directory](https://specstream.ai/subprocessors), the sub-processor lists of SaaS and AI companies read from each company's own trust center.

## Save the key once

```python
from prefect_specstream import SpecStreamCredentials

SpecStreamCredentials(api_key="ss_live_...").save("specstream")
```

Without an `api_key`, the block reads `SPECSTREAM_API_KEY` from the environment.

## Use it in a flow

```python
from prefect import flow
from prefect_specstream import SpecStreamCredentials, extract_pages, web_search


@flow
def read_the_web(question: str):
    credentials = SpecStreamCredentials.load("specstream")
    found = web_search(question, credentials)
    urls = [source["url"] for source in found["sources"][:3]]
    pages = extract_pages(urls, credentials)
    return found, pages
```

| Task | Arguments | Returns |
| --- | --- | --- |
| `web_search` | `query`, `specstream_credentials`, `speed` (`"default"` or `"fast"`), `num`, `passages` | The `data` object of the reply: `sources`, and on the default speed `answer` and `rows` |
| `extract_pages` | `urls`, `specstream_credentials`, `format` (`"markdown"` or `"text"`) | `{"results": [...]}`, one result per URL. Lists longer than 20 URLs are sent in calls of 20. |

## Get a written report

```python
from prefect import flow
from prefect_specstream import SpecStreamCredentials, research_report


@flow
def weekly_brief():
    credentials = SpecStreamCredentials.load("specstream")
    report = research_report(
        "How do the EU and the US regulate stablecoin reserves in 2026?",
        credentials,
        depth="quick",
    )
    print(report["content"])       # the report in Markdown, with numbered citations
    return report["citations"]     # each cited sentence's page, read time and excerpt
```

`research_report` starts one report, waits until it is written (one to five minutes) and returns `research_id`, `depth`, `price_usd`, `title`, `content`, `citations` and `sources`. You set `depth` in code, so the price of a run is fixed before it starts. A retry in the same hour with the same question and depth returns the report that was already started; it is not bought twice.

To start a report in one flow and read it in another, use the tasks:

| Task | Arguments | Returns |
| --- | --- | --- |
| `start_research` | `question`, `specstream_credentials`, `depth` (`"quick"`, `"standard"` or `"deep"`), `options` | The run, with its `id`, `status` and `price_usd` |
| `get_research` | `research_id`, `specstream_credentials` | The run, with `report` when it is completed. Costs nothing. |
| `wait_for_research` | `research_id`, `specstream_credentials`, `wait_seconds`, `poll_seconds` | The completed run. Raises `SpecStreamError` when the run fails or is still running after `wait_seconds`. |

A refused call raises `SpecStreamError` with the API's message and `status_code`. The tasks do not retry on their own; add retries with `web_search.with_options(retries=2)`.

API reference: https://specstream.ai/docs/api

## License

MIT
