# gptme-specstream

[SpecStream](https://specstream.ai) is the live web data engine for teams and agents. One platform to build, search, extract, enrich, map, and monitor data across the entire web.

This package is a [gptme](https://github.com/gptme/gptme) plugin. It gives the agent the `specstream` tool:

| Function | What it does | Cost |
| --- | --- | --- |
| `search_web(query, passages=False, speed=None)` | Calls `GET /v1/web-search` and returns the answer, matching rows and ranked sources, with the text of the top pages when `passages=True`. `speed="fast"` returns the ranked results in about a second | $5 per 1,000 searches of up to 10 results; a fast search costs $1 per 1,000 |
| `read_pages(urls, format="markdown")` | Calls `POST /v1/extract` and returns the main text, title and published date of 1 to 20 web pages, PDF, Word or Excel files | $0.80 per 1,000 pages (pages with no text are free) |

## Install

```bash
pipx inject gptme gptme-specstream     # or: pip install gptme-specstream, in gptme's environment
export SPECSTREAM_API_KEY=ss_live_...  # Agents & API in your SpecStream workspace
gptme --tools specstream,ipython "Who won the 2025 Nobel Prize in Physics? Quote the announcement."
```

gptme finds the plugin through its `gptme.plugins` entry point. The key can also stay in gptme's config:

```toml
# ~/.config/gptme/config.toml
[env]
SPECSTREAM_API_KEY = "ss_live_..."
```

A free account comes with $2 of credit, enough for 2,000 fast searches or 2,500 pages, and needs no card: [specstream.ai](https://specstream.ai/signup).

## As a folder plugin

Without pip, clone the repository and point gptme at the folder that holds `gptme_specstream/`:

```toml
[plugins]
paths = ["~/src/specstream-tools/packages/gptme-specstream"]
```

`httpx` is already installed with gptme.

## Settings

| Setting | Default | What it does |
| --- | --- | --- |
| `SPECSTREAM_API_KEY` | | The API key, from the environment or `[env]` |
| `[plugin.specstream] base_url` | `https://api.specstream.ai` | The API address (`SPECSTREAM_BASE_URL` also works) |

A failed call raises `SpecStreamError` with the API message, which the agent reads and acts on.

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

MIT licensed.

## More from SpecStream

- **Ready lists first.** The hosted [MCP server](https://specstream.ai/docs/mcp) has `find_ready_list`: it finds a list SpecStream already keeps current (companies, places or records) at no charge, before you pay for a new find. The newest 100 rows of a ready list are $15, tax included. Browse them in the [Dataset Finder](https://specstream.ai/tools/dataset-finder) or the [Hugging Face Space](https://huggingface.co/spaces/SpecStreamAI/global-b2b-dataset-finder).
- **Drop in search routes.** Change one base address and keep your code: Google Custom Search JSON API (Google ends it for existing customers on January 1, 2027), Exa, SerpApi (`google`, `google_news`, `google_images` and `bing_images` engines), Tavily, Brave Search, Firecrawl and Bing Web Search v7. Guides at [specstream.ai/migrate](https://specstream.ai/migrate).
- **Prices.** $1 per 1,000 fast searches, $5 per 1,000 default searches, $0.80 per 1,000 pages read, $4 per 1,000 backlink lookups and $0.50 per 1,000 authority checks. The [Search Pack](https://specstream.ai/deals#packs) is 80,000 fast searches for $49. A top up of $1,000 or more adds 20%, so $1,000 buys $1,200 of credit. The Pro Pass is $49 a month with $49 of API credit and 5,000 ready list rows. New accounts start with $2 of credit, no card.
- **GitHub Marketplace.** [DORA Subprocessor Check](https://github.com/marketplace/actions/specstream-dora-subprocessor-check) and [Backlink and Authority Check](https://github.com/marketplace/actions/specstream-backlink-and-authority-check).
- **Open data on Zenodo.** [SaaS AI subprocessors](https://doi.org/10.5281/zenodo.24808877), [US chain store locations](https://doi.org/10.5281/zenodo.24808908), [industrial manufacturers and B2B suppliers](https://doi.org/10.5281/zenodo.24808956) and [US federal expiring contracts with EU and UK tenders](https://doi.org/10.5281/zenodo.24808928).
- **For agents.** The [AI catalog](https://specstream.ai/.well-known/ai-catalog.json) points agents to the MCP server card, the A2A agent card, the OpenAPI document, x402 and llms.txt.
