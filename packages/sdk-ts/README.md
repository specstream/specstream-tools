# @specstream/sdk

The TypeScript client for [SpecStream](https://specstream.ai), the live web data engine for teams and agents: the Search API, the Extract API and Deep Search, each result with its source URL.

Developers use it as an Exa or Tavily alternative for agent search, as the drop in for Google Custom Search, as a backlinks and domain authority API, and as a DORA sub-processor API.

```bash
npm install @specstream/sdk
export SPECSTREAM_API_KEY=ss_live_...   # Agents & API in your SpecStream workspace
```

A free account comes with $2 of credit, enough for 2,000 fast searches, and needs no card: [specstream.ai](https://specstream.ai/signup). The client needs Node 22 or newer.

SpecStream is hosted in the EU and is first on 15 public search, research and extraction benchmarks: AA-Omniscience 82.67% on all 600 questions, SurfBench v2 84.6, WideSearch on all 200 official tasks over 4 trials, FRAMES 90.78% and TRACE Extract v6 88.51%. Scores and method: [specstream.ai/benchmarks](https://specstream.ai/benchmarks). Every raw answer: [Hugging Face](https://huggingface.co/datasets/SpecStreamAI/benchmark-results).

## Search and read pages

```ts
import { Client } from "@specstream/sdk";

const client = new Client({ apiKey: process.env.SPECSTREAM_API_KEY! });

const results = await client.webSearch({ q: "latest stable release of PostgreSQL", speed: "fast" });

const pages = await client.extractPages({ urls: ["https://www.postgresql.org/about/news/"], format: "markdown" });
```

| Method | Calls | Cost |
| --- | --- | --- |
| `webSearch` | `GET /v1/web-search` | $5 per 1,000 searches of up to 10 results, or $1 per 1,000 with `speed: "fast"` |
| `extractPages` | `POST /v1/extract`, 1 to 20 URLs (web pages, PDF, Word, Excel) | $0.80 per 1,000 pages; a page with no text is not charged |
| `compile`, `getFind`, `rows`, `export` | Deep Search: a request in plain words becomes structured rows | 5 cents, 15 cents or $1 a delivered row |

`mapSite`, `startCrawl` and `getCrawl` map and crawl a site. `getAccountUsage` and `listAccountRequests` read what each key spent. A failed call throws `SpecstreamError` with the HTTP status and the response body.

## Moving off Google Custom Search

Google ends its Custom Search JSON API for existing customers on January 1, 2027. SpecStream answers the same call in Google's shape, so the move is one line: change the base address from `https://www.googleapis.com` to `https://api.specstream.ai`.

```bash
curl "https://api.specstream.ai/customsearch/v1?key=$SPECSTREAM_API_KEY&q=open+source+vector+databases&num=10"
```

`items[].title`, `link`, `snippet` and `displayLink` come back as before. `cx` is accepted and not needed. Each call runs on the fast tier at $1 per 1,000. Guide: [specstream.ai/migrate/google-custom-search](https://specstream.ai/migrate/google-custom-search). Test your own query side by side first: [Google CSE migrator](https://specstream.ai/tools/google-cse-migrator).

## Link graph API: backlinks and domain authority

The same key reads the link graph of SpecStream's own web index, 223.9M scored domains, with no live crawl. Each route also takes `POST` with the same fields as JSON, and a call the index does not answer is free.

| Route | Returns | Cost |
| --- | --- | --- |
| `GET /v1/authority?domains=stripe.com,notion.com` | Authority score (0 to 100), estimated global rank, referring domain and outbound host counts, up to 100 domains a call | $0.50 per 1,000 calls of 1 to 10 domains, $2 per 1,000 of 11 to 100 |
| `GET /v1/backlinks?target=stripe.com` | Inbound or outbound referring domains or linking pages (`mode=domains\|pages`, `direction=inbound\|outbound`), up to 100 rows, `offset` to 10,000 | $4 per 1,000 calls |
| `GET /v1/anchors?target=stripe.com` | Anchor texts and most linked pages, ordered by referring domains | $3 per 1,000 calls |
| `GET /v1/site-intel?domain=stripe.com` | Authority, rank, site profile, published contacts, schema items, outbound hosts and top anchors in one call | $10 per 1,000 calls |

```bash
curl -H "Authorization: Bearer $SPECSTREAM_API_KEY" \
  "https://api.specstream.ai/v1/backlinks?target=stripe.com&mode=domains"
```

Try it free in the browser: [Backlink Checker](https://specstream.ai/tools/backlink-checker). The top 10,000 domains of the graph are an open CC BY 4.0 dataset on [GitHub](https://github.com/Specstreamai/open-web-authority-10k), [Hugging Face](https://huggingface.co/datasets/SpecStreamAI/open-web-authority-10k) and [Kaggle](https://www.kaggle.com/datasets/specstream/open-web-authority-10k).

## EU DORA Register of Information: sub-processor API

`GET /v1/data/dora/subprocessors` returns a vendor's sub-processors as DORA (Regulation (EU) 2024/2956) `B_05.01` and `B_05.02` rows, with the GLEIF Level 1 LEI and the Level 2 ultimate parent LEI, at $0.05 a lookup. `format=roi_csv` gives the rows ready for the register; send an `Idempotency-Key` header and a retry with the same key is charged once.

```bash
curl -H "Authorization: Bearer $SPECSTREAM_API_KEY" -H "Idempotency-Key: stripe-2026-12" \
  "https://api.specstream.ai/v1/data/dora/subprocessors?domain=stripe.com&format=roi_csv"
```

Free check in the browser: [DORA sub-processor check](https://specstream.ai/tools/dora-subprocessor-check).

## More

- [Search API](https://specstream.ai/docs/search-api), [Extract API](https://specstream.ai/docs/extract-api) and [API docs](https://specstream.ai/docs/api)
- [Pricing](https://specstream.ai/pricing)
- [Python client](https://pypi.org/project/specstream-client/) and [command line](https://www.npmjs.com/package/@specstream/cli)
- Support: support@specstream.ai
