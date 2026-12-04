# griptape-specstream

SpecStream drivers for [Griptape](https://github.com/griptape-ai/griptape): live web search and page reading for Griptape agents, pipelines and workflows.

- `SpecStreamWebSearchDriver`: a web search driver on the SpecStream Search API, $5 per 1,000 searches of up to 10 results, or $1 per 1,000 with `speed="fast"`.
- `SpecStreamWebScraperDriver`: a web scraper driver on the SpecStream Extract API, $0.80 per 1,000 pages. A page with no text is not charged. It reads web pages, PDF, Word and Excel files.

## Install

```bash
pip install griptape-specstream
export SPECSTREAM_API_KEY=ss_live_...   # Agents & API in your SpecStream workspace
```

A free account comes with $2 of credit, enough for 2,000 fast searches or 2,500 pages, and needs no card: [specstream.ai](https://specstream.ai/signup).

## Use it

```python
from griptape.loaders import WebLoader
from griptape.structures import Agent
from griptape.tools import WebScraperTool, WebSearchTool

from griptape.specstream import SpecStreamWebScraperDriver, SpecStreamWebSearchDriver

agent = Agent(
    tools=[
        WebSearchTool(web_search_driver=SpecStreamWebSearchDriver()),
        WebScraperTool(web_loader=WebLoader(web_scraper_driver=SpecStreamWebScraperDriver())),
    ]
)
agent.run("Who won the 2025 Nobel Prize in Physics? Read the announcement page and quote one line.")
```

The agent needs a prompt driver too; Griptape's default reads `OPENAI_API_KEY`.

`search()` returns a `ListArtifact` of `JsonArtifact`s: first the answer, when the question has one, with the page it was read from, then one item per result with its `title`, `url`, `site` and `snippet`.

| Argument | Default | What it does |
| --- | --- | --- |
| `api_key` | `SPECSTREAM_API_KEY` | The SpecStream API key |
| `results_count` | `5` | How many results come back, 1 to 100 |
| `speed` | `None` | `"fast"` for the fast tier ($1 per 1,000 searches) |
| `passages` | `False` | Adds the text of each top page closest to the query (`excerpt`) |
| `include_answer` | `True` | Puts the answer first when the question has one |
| `params` | `{}` | More Search API parameters, for example `{"country": "DE"}` |
| `base_url`, `session` | | The API address and a shared `requests.Session` |

`SpecStreamWebScraperDriver` takes `api_key`, `base_url`, `session` and `format` (`"markdown"`, the default, or `"text"`). The artifact's `meta` holds the page's `url` and `title`.

A call SpecStream refuses raises `SpecStreamError` with the API's message and `status_code`.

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

## Develop

```bash
pip install -e ".[test]"
pytest -q
```

The tests answer from a scripted SpecStream and spend nothing.

API reference: [specstream.ai/docs/api](https://specstream.ai/docs/api). License: MIT.

## More from SpecStream

- **Ready lists first.** The hosted [MCP server](https://specstream.ai/docs/mcp) has `find_ready_list`: it finds a list SpecStream already keeps current (companies, places or records) at no charge, before you pay for a new find. The newest 100 rows of a ready list are $15, tax included. Browse them in the [Dataset Finder](https://specstream.ai/tools/dataset-finder) or the [Hugging Face Space](https://huggingface.co/spaces/SpecStreamAI/global-b2b-dataset-finder).
- **Drop in search routes.** Change one base address and keep your code: Google Custom Search JSON API (Google ends it for existing customers on January 1, 2027), Exa, SerpApi (`google`, `google_news`, `google_images` and `bing_images` engines), Tavily, Brave Search, Firecrawl and Bing Web Search v7. Guides at [specstream.ai/migrate](https://specstream.ai/migrate).
- **Prices.** $1 per 1,000 fast searches, $5 per 1,000 default searches, $0.80 per 1,000 pages read, $4 per 1,000 backlink lookups and $0.50 per 1,000 authority checks. The [Search Pack](https://specstream.ai/deals#packs) is 80,000 fast searches for $49. A top up of $1,000 or more adds 20%, so $1,000 buys $1,200 of credit. The Pro Pass is $49 a month with $49 of API credit and 5,000 ready list rows. New accounts start with $2 of credit, no card.
- **GitHub Marketplace.** [DORA Subprocessor Check](https://github.com/marketplace/actions/specstream-dora-subprocessor-check) and [Backlink and Authority Check](https://github.com/marketplace/actions/specstream-backlink-and-authority-check).
- **Open data on Zenodo.** [SaaS AI subprocessors](https://doi.org/10.5281/zenodo.24808877), [US chain store locations](https://doi.org/10.5281/zenodo.24808908), [industrial manufacturers and B2B suppliers](https://doi.org/10.5281/zenodo.24808956) and [US federal expiring contracts with EU and UK tenders](https://doi.org/10.5281/zenodo.24808928).
- **For agents.** The [AI catalog](https://specstream.ai/.well-known/ai-catalog.json) points agents to the MCP server card, the A2A agent card, the OpenAPI document, x402 and llms.txt.
