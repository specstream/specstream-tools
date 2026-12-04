# temporal-specstream

SpecStream for [Temporal](https://temporal.io): live web search and page reading as durable Activities, in one Plugin.

A Workflow that searches the web or reads a page gets Temporal's guarantees for that call: a timeout, retries with backoff, and a result that is recorded once and replayed, so a Workflow that restarts does not pay for the same search twice.

The Plugin registers two Activities:

1. Search API: `specstream.web_search` calls `GET /v1/web-search`, $5 per 1,000 searches of up to 10 results, or $1 on the fast tier. The most accurate web search API in the world (scores and method: https://specstream.ai/benchmarks).
2. Extract API: `specstream.extract` calls `POST /v1/extract`, up to 20 URLs a call (web pages, PDF, Word, Excel), $0.80 per 1,000 pages. A page with no text is not charged.

Deep Search, structured rows priced per row, is not in this package yet.

## Install

```bash
pip install temporal-specstream
```

It needs Python 3.11 or later and `temporalio` 1.19 or later.
A free account comes with $2 of credit, enough for 2,000 fast searches or 2,500 pages, and needs no card: [specstream.ai](https://specstream.ai/signup).
Create a key under Agents & API in the workspace and set it on the Worker as `SPECSTREAM_API_KEY`.

## Use it

Give the Plugin to the Client. A Worker made from that Client has the Activities.

```python
import asyncio
from datetime import timedelta

from temporalio import workflow
from temporalio.client import Client
from temporalio.worker import Worker

from temporal_specstream import ExtractInput, SpecStreamActivities, SpecStreamPlugin, WebSearchInput


@workflow.defn
class ResearchWorkflow:
    @workflow.run
    async def run(self, question: str) -> dict:
        found = await workflow.execute_activity(
            SpecStreamActivities.web_search,
            WebSearchInput(q=question),
            start_to_close_timeout=timedelta(seconds=60),
        )
        urls = [source["url"] for source in found.get("sources", [])[:3]]
        pages = await workflow.execute_activity(
            SpecStreamActivities.extract,
            ExtractInput(urls=urls),
            start_to_close_timeout=timedelta(seconds=120),
        )
        return {"answer": found.get("answer"), "pages": pages}


async def main() -> None:
    client = await Client.connect("localhost:7233", plugins=[SpecStreamPlugin()])
    async with Worker(client, task_queue="research", workflows=[ResearchWorkflow]):
        print(await client.execute_workflow(
            ResearchWorkflow.run, "Temporal Python SDK plugins", id="research-1", task_queue="research"
        ))


asyncio.run(main())
```

A Workflow written in another language calls the same Activities by name, `specstream.web_search` and `specstream.extract`, on the task queue of a Python Worker that has the Plugin.

## Activities

| Activity | Input | Returns |
| --- | --- | --- |
| `specstream.web_search` | `WebSearchInput(q, speed="default", passages=False)`. `speed="fast"` answers sooner at the fast price. `passages=True` adds the passages of the top pages. | The Search API's answer: `kind`, `answer`, `rows`, `sources` and, with passages, `passages`. |
| `specstream.extract` | `ExtractInput(urls, format="text")`. 1 to 20 URLs, as `text` or `markdown`. | The Extract API's answer: the main text, title and published date of each page. |

## Failures and retries

- A request that SpecStream refuses (a wrong key, a wrong argument, no credit left) raises an `ApplicationError` of type `SpecStreamError` that is not retried, so the Workflow sees it at once.
- A rate limit (429), a server error (5xx) or a network error raises a retryable `ApplicationError`. The Activity's retry policy decides how many attempts follow.

## The key

`SpecStreamPlugin(api_key=...)` takes the key, or each call reads `SPECSTREAM_API_KEY` from the Worker's environment.
The key stays on the Worker. It is never an Activity input, so it never enters Workflow history.

## Options

`SpecStreamPlugin(api_key=None, base_url="https://api.specstream.ai", timeout=60.0, transport=None)`.
`transport` is an `httpx` transport that replaces the network, for tests.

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
