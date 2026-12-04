# tap-specstream

A [Singer](https://www.singer.io/) tap for [SpecStream](https://specstream.ai), built with the [Meltano Singer SDK](https://sdk.meltano.com).

SpecStream is the live web data engine. One platform to build, search, extract, enrich, map, and monitor data across the entire web. Three products: Search API (`GET /v1/web-search`, $5 per 1,000 searches of up to 10 results, or $1 on the fast tier, the most accurate web search API in the world, proof at https://specstream.ai/benchmarks), Extract API (`POST /v1/extract`, up to 20 URLs a call, $0.80 per 1,000 pages, a page with no text is free) and Deep Search (structured rows, 5¢, 15¢ or $1 a row). You ask in plain words for the data you need, and it returns every match as structured data, each value with the page it was read from. Each request becomes a list in your SpecStream workspace.

This tap reads those lists into any Singer target or Meltano project. It only reads: it never starts a request or spends from your SpecStream balance.

## Streams

- `lists`: one row per list (found, imported or combined) with its name, kind, record count, creation time and link. Incremental on `created_at`: later runs read only lists made since the last run. A SpecStream schedule delivers new and changed records as a new list, so they arrive on the next run.
- `records`: one row per record, a child of `lists`. `values` maps each column's label to its value; `cells` keeps every value with its `source_url` (the page it was read from) and `observed_at`. `entity_id` is the same for a company, place, person or posting in every list, so records join across lists.

A value SpecStream couldn't find is null.

## Settings

| Setting | Required | Description |
| --- | --- | --- |
| `api_key` | yes | A SpecStream API key. Create one under **Agents & API** at specstream.ai. The tap only reads, so a key with a $0 spending limit is enough. |
| `start_date` | no | Read only lists created after this time. |
| `api_url` | no | Defaults to `https://api.specstream.ai`. |

New SpecStream accounts get $2 of credit, no card.

## Use it with Meltano

```bash
meltano add extractor tap-specstream --from-ref https://raw.githubusercontent.com/specstream/specstream-tools/main/integrations/meltano/tap-specstream.yml
meltano config tap-specstream set api_key <your key>
meltano run tap-specstream target-duckdb
```

Or install it directly:

```bash
pip install tap-specstream
tap-specstream --config config.json | target-jsonl
```

## Test

```bash
pip install -e ".[test]"
SPECSTREAM_API_KEY=<key> pytest
```

Questions: support@specstream.ai or the [API reference](https://specstream.ai/docs/api).

## More from SpecStream

- **Ready lists first.** The hosted [MCP server](https://specstream.ai/docs/mcp) has `find_ready_list`: it finds a list SpecStream already keeps current (companies, places or records) at no charge, before you pay for a new find. The newest 100 rows of a ready list are $15, tax included. Browse them in the [Dataset Finder](https://specstream.ai/tools/dataset-finder) or the [Hugging Face Space](https://huggingface.co/spaces/SpecStreamAI/global-b2b-dataset-finder).
- **Drop in search routes.** Change one base address and keep your code: Google Custom Search JSON API (Google ends it for existing customers on January 1, 2027), Exa, SerpApi (`google`, `google_news`, `google_images` and `bing_images` engines), Tavily, Brave Search, Firecrawl and Bing Web Search v7. Guides at [specstream.ai/migrate](https://specstream.ai/migrate).
- **Prices.** $1 per 1,000 fast searches, $5 per 1,000 default searches, $0.80 per 1,000 pages read, $4 per 1,000 backlink lookups and $0.50 per 1,000 authority checks. The [Search Pack](https://specstream.ai/deals#packs) is 80,000 fast searches for $49. A top up of $1,000 or more adds 20%, so $1,000 buys $1,200 of credit. The Pro Pass is $49 a month with $49 of API credit and 5,000 ready list rows. New accounts start with $2 of credit, no card.
- **GitHub Marketplace.** [DORA Subprocessor Check](https://github.com/marketplace/actions/specstream-dora-subprocessor-check) and [Backlink and Authority Check](https://github.com/marketplace/actions/specstream-backlink-and-authority-check).
- **Open data on Zenodo.** [SaaS AI subprocessors](https://doi.org/10.5281/zenodo.24808877), [US chain store locations](https://doi.org/10.5281/zenodo.24808908), [industrial manufacturers and B2B suppliers](https://doi.org/10.5281/zenodo.24808956) and [US federal expiring contracts with EU and UK tenders](https://doi.org/10.5281/zenodo.24808928).
- **For agents.** The [AI catalog](https://specstream.ai/.well-known/ai-catalog.json) points agents to the MCP server card, the A2A agent card, the OpenAPI document, x402 and llms.txt.
