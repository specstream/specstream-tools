# dagster-specstream

[SpecStream](https://specstream.ai) is the live web data engine. One platform to build, search, extract, enrich, map, and monitor data across the entire web.

Ask for any dataset in plain words, and SpecStream builds it from the entire live web: every match found, extracted and enriched into structured records, then monitored for change. It runs through the API and MCP, and inside Sheets, CRMs, Slack, n8n, Zapier and the other tools teams already use.

Source URL and read time on every value.

This package is the SpecStream integration for Dagster 1.8 and later: one resource, `SpecStreamResource`, for assets and ops.

```bash
pip install dagster-specstream
```

## Resource

Put your API key (Agents & API in your SpecStream workspace) in `SPECSTREAM_API_KEY` and add the resource to your definitions:

```python
from dagster import Definitions, EnvVar
from dagster_specstream import SpecStreamResource

defs = Definitions(
    assets=[...],
    resources={"specstream": SpecStreamResource(api_key=EnvVar("SPECSTREAM_API_KEY"))},
)
```

A free account comes with $2 of credit, enough for 2,000 fast searches or 2,500 pages, and needs no card: [specstream.ai](https://specstream.ai/signup).

| Method | API | Price |
| --- | --- | --- |
| `web_search(query, speed=..., num=...)` | Search API, `GET /v1/web-search` | $5 per 1,000 searches of up to 10 results; $1 per 1,000 with `speed="fast"` |
| `extract_pages(urls, format=...)` | Extract API, `POST /v1/extract`, 1 to 20 URLs | $0.80 per 1,000 pages; a page with no text is not charged |
| `deep_search(context, request, max_results=..., max_price_usd=...)` | Deep Search | 5 cents, 15 cents or $1 per delivered row |

Each method returns the API's reply as a dict.

```python
from dagster import AssetExecutionContext, RetryPolicy, asset
from dagster_specstream import SpecStreamResource


@asset
def release_news(specstream: SpecStreamResource) -> dict:
    return specstream.web_search("Dagster latest release", speed="fast")


@asset
def release_page(release_news: dict, specstream: SpecStreamResource) -> dict:
    return specstream.extract_pages(release_news["sources"][0]["url"])


@asset(retry_policy=RetryPolicy(max_retries=3))
def orchestrators(context: AssetExecutionContext, specstream: SpecStreamResource) -> list[dict]:
    result = specstream.deep_search(
        context,
        "Open-source workflow orchestrators with their website and license",
        max_results=25,
        max_price_usd=5,
    )
    return result["rows"]
```

`deep_search` starts a run only when its quoted maximum is at or below `max_price_usd`; otherwise nothing runs and the step fails with the price, without a retry. The idempotency key comes from the run (the first run's id when a run is re-executed), the asset and the partition, so a retry or a re-execution continues the same list and never buys it twice. Pass `idempotency_key` to choose it yourself. When the list is still running after `wait_seconds` (420 by default), the step asks Dagster to retry it (`retries_while_running`, 3 by default) and the retry picks the list up. The result holds `list_id`, `status`, `list_link`, `row_count` and `rows`; each row carries `source_url` and `checked_at`.

`find_list(request, max_results=..., max_price_usd=..., idempotency_key=...)` is the same call without Dagster's handling: it returns every status, `needs_edit` and `over_maximum` included.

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

## License

MIT

## More from SpecStream

- **Ready lists first.** The hosted [MCP server](https://specstream.ai/docs/mcp) has `find_ready_list`: it finds a list SpecStream already keeps current (companies, places or records) at no charge, before you pay for a new find. The newest 100 rows of a ready list are $15, tax included. Browse them in the [Dataset Finder](https://specstream.ai/tools/dataset-finder) or the [Hugging Face Space](https://huggingface.co/spaces/SpecStreamAI/global-b2b-dataset-finder).
- **Drop in search routes.** Change one base address and keep your code: Google Custom Search JSON API (Google ends it for existing customers on January 1, 2027), Exa, SerpApi (`google`, `google_news`, `google_images` and `bing_images` engines), Tavily, Brave Search, Firecrawl and Bing Web Search v7. Guides at [specstream.ai/migrate](https://specstream.ai/migrate).
- **Prices.** $1 per 1,000 fast searches, $5 per 1,000 default searches, $0.80 per 1,000 pages read, $4 per 1,000 backlink lookups and $0.50 per 1,000 authority checks. The [Search Pack](https://specstream.ai/deals#packs) is 80,000 fast searches for $49. A top up of $1,000 or more adds 20%, so $1,000 buys $1,200 of credit. The Pro Pass is $49 a month with $49 of API credit and 5,000 ready list rows. New accounts start with $2 of credit, no card.
- **GitHub Marketplace.** [DORA Subprocessor Check](https://github.com/marketplace/actions/specstream-dora-subprocessor-check) and [Backlink and Authority Check](https://github.com/marketplace/actions/specstream-backlink-and-authority-check).
- **Open data on Zenodo.** [SaaS AI subprocessors](https://doi.org/10.5281/zenodo.24808877), [US chain store locations](https://doi.org/10.5281/zenodo.24808908), [industrial manufacturers and B2B suppliers](https://doi.org/10.5281/zenodo.24808956) and [US federal expiring contracts with EU and UK tenders](https://doi.org/10.5281/zenodo.24808928).
- **For agents.** The [AI catalog](https://specstream.ai/.well-known/ai-catalog.json) points agents to the MCP server card, the A2A agent card, the OpenAPI document, x402 and llms.txt.
