# pydantic-ai-specstream

[SpecStream](https://specstream.ai) is the live web data engine for teams and agents. One platform to build, search, extract, enrich, map, and monitor data across the entire web.

Ask for any dataset in plain words, and SpecStream builds it from the entire live web: every match found, extracted and enriched into structured records, then monitored for change. It runs through the API and MCP, and inside Sheets, CRMs, Slack, n8n, Zapier and the other tools teams already use.

Source URL and read time on every value.

Three products:

1. Search API: `GET /v1/web-search`, $5 per 1,000 searches of up to 10 results, or $1 on the fast tier. The most accurate web search API in the world (scores and method: https://specstream.ai/benchmarks).
2. Extract API: `POST /v1/extract`, up to 20 URLs a call (web pages, PDF, Word, Excel), $0.80 per 1,000 pages. A page with no text is not charged.
3. Deep Search: Ask in plain words. Get every match on the live web, in structured rows. Priced per row.

## Install

```bash
pip install pydantic-ai-specstream
export SPECSTREAM_API_KEY=ss_live_...   # Agents & API in your SpecStream workspace
```

A free account comes with $2 of credit, enough for 2,000 fast searches or 2,500 pages, and needs no card: [specstream.ai](https://specstream.ai/signup).

SpecStream is hosted in the EU and is first on 15 public search, research and extraction benchmarks: AA-Omniscience 82.67% on all 600 questions, SurfBench v2 84.6, WideSearch on all 200 official tasks over 4 trials, FRAMES 90.78% and TRACE Extract v6 88.51%. Scores and method: [specstream.ai/benchmarks](https://specstream.ai/benchmarks). Every raw answer: [Hugging Face](https://huggingface.co/datasets/SpecStreamAI/benchmark-results).

## Moving off Google Custom Search

Google ends its Custom Search JSON API for existing customers on January 1, 2027. SpecStream answers the same call in Google's shape, so the move is one line: change the base address from `https://www.googleapis.com` to `https://api.specstream.ai`.

```bash
curl "https://api.specstream.ai/customsearch/v1?key=$SPECSTREAM_API_KEY&q=open+source+vector+databases&num=10"
```

`items[].title`, `link`, `snippet` and `displayLink` come back as before. `cx` is accepted and not needed. Each call runs on the fast tier at $1 per 1,000, against Google's $5 per 1,000, and the Extract API reads the pages at $0.80 per 1,000. Guide: [specstream.ai/migrate/google-cse](https://specstream.ai/migrate/google-cse).

More from the same engine: the [sub-processor directory](https://specstream.ai/subprocessors), the sub-processor lists of SaaS and AI companies read from each company's own trust center.

## Link graph and EU DORA data on the same key

The same API key reads SpecStream's own link graph and its EU DORA register data, from the same balance.

```bash
curl -H "Authorization: Bearer $SPECSTREAM_API_KEY" "https://api.specstream.ai/v1/authority?domains=stripe.com,notion.com"
curl -H "Authorization: Bearer $SPECSTREAM_API_KEY" "https://api.specstream.ai/v1/backlinks?target=stripe.com&mode=domains"
curl -H "Authorization: Bearer $SPECSTREAM_API_KEY" "https://api.specstream.ai/v1/data/dora/subprocessors?domain=stripe.com&format=json"
```

`/v1/authority` gives the authority score (0 to 100), estimated global rank, referring domains and outbound hosts of up to 100 domains in one call: $0.50 per 1,000 calls of 1 to 10 domains, $2 per 1,000 calls of 11 to 100. `/v1/backlinks` lists the referring domains or linking pages of a site, inbound or outbound, $4 per 1,000 calls. Both answer from SpecStream's own web index with no live crawl. `/v1/data/dora/subprocessors` returns a vendor's sub-processors as EU DORA Register of Information rows (`B_05.01` and `B_05.02`) with GLEIF LEIs, $0.05 a lookup; `format=roi_csv` gives the register file.

## Use it as a capability

```python
from pydantic_ai import Agent
from pydantic_ai_specstream import SpecStreamCapability

agent = Agent('openai:gpt-5', capabilities=[SpecStreamCapability()])

result = agent.run_sync('Who won the 2025 Nobel Prize in Physics? Read the announcement page and quote one line.')
print(result.output)
```

The example needs `SPECSTREAM_API_KEY` and a model, here `pip install "pydantic-ai-slim[openai]"` with `OPENAI_API_KEY`. Any Pydantic AI model works.

`SpecStreamCapability` gives the agent the `specstream_search` and `specstream_extract` tools and instructions for when to call each. A call the API refuses as bad input goes back to the model as a `ModelRetry`, so the model corrects it. Every other failure raises `SpecStreamError`.

| Argument | Default | What it does |
| --- | --- | --- |
| `api_key` | `SPECSTREAM_API_KEY` | The SpecStream API key |
| `search` | `True` | Adds `specstream_search` (Search API) |
| `extract` | `True` | Adds `specstream_extract` (Extract API) |
| `passages` | `False` | Adds the text of the top pages to every search |
| `speed` | API default | `"fast"` returns the ranked results in about a second; a fast search costs $1 per 1,000 |
| `instructions` | built in | Your own guidance, or `None` for none |
| `base_url`, `client` | | The API address and a shared `httpx.AsyncClient` |
| `id`, `description`, `defer_loading` | | The standard capability fields. `defer_loading=True` needs an `id` |

It also loads from an [agent spec](https://ai.pydantic.dev/agent-spec/):

```yaml
# agent.yaml
model: openai:gpt-5
capabilities:
  - SpecStreamCapability:
      passages: true
```

```python
from pydantic_ai import Agent
from pydantic_ai_specstream import SpecStreamCapability

agent = Agent.from_file('agent.yaml', custom_capability_types=[SpecStreamCapability])
```

## Tools and toolset

| Function | What it gives the agent | Cost |
| --- | --- | --- |
| `specstream_search_tool()` | A `specstream_search` tool: calls `GET /v1/web-search` and returns the answer, matching rows and ranked sources, with page passages when `passages=True`. `speed="fast"` runs the fast search | $5 per 1,000 searches of up to 10 results; a fast search costs $1 per 1,000 |
| `specstream_extract_tool()` | A `specstream_extract` tool: calls `POST /v1/extract` and returns the main text, title and published date of 1 to 20 web pages, PDF, Word or Excel files | $0.80 per 1,000 pages (pages with no text are free) |
| `specstream_toolset()` | A `FunctionToolset` with both tools, for `Agent(toolsets=[...])` | |

Each function takes `api_key` (default: the `SPECSTREAM_API_KEY` environment variable), `base_url` and a shared `httpx.AsyncClient` as `client`. A failed call raises `SpecStreamError` with the API message.

MIT licensed.
