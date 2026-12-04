# @specstream/cli

The `specstream` command: web search, page reading and Deep Search from the terminal, with one [SpecStream](https://specstream.ai) key.

Developers use it as an Exa or Tavily alternative for agent search, as the drop in for Google Custom Search, as a backlinks and domain authority API, and as a DORA sub-processor API.

```sh
npm install -g @specstream/cli
export SPECSTREAM_API_KEY=...   # Agents & API at https://specstream.ai/workspace
specstream search "What is the latest stable release of PostgreSQL?"
```

Or run it once without an install: `npx @specstream/cli search "..."`. The package has no dependencies and needs Node 20 or newer.

SpecStream is hosted in the EU and is first on 15 public search, research and extraction benchmarks: AA-Omniscience 82.67% on all 600 questions, SurfBench v2 84.6, WideSearch on all 200 official tasks over 4 trials, FRAMES 90.78% and TRACE Extract v6 88.51%. Scores and method: [specstream.ai/benchmarks](https://specstream.ai/benchmarks). Every raw answer: [Hugging Face](https://huggingface.co/datasets/SpecStreamAI/benchmark-results).

## Single binary

No Node on the machine? Each release has one file per system, with nothing else to install:

| System | File |
| --- | --- |
| Linux x64 | `specstream-linux-x64` |
| Linux arm64 | `specstream-linux-arm64` |
| macOS Apple silicon | `specstream-macos-arm64` |
| macOS Intel | `specstream-macos-x64` |
| Windows x64 | `specstream-windows-x64.exe` |

```sh
curl -fsSL -o specstream https://github.com/specstream/specstream-tools/releases/download/cli-v0.3.0/specstream-linux-x64
chmod +x specstream
./specstream --version
```

`SHA256SUMS` in the same release holds each file's checksum.

## Search

```sh
specstream search "What is the latest stable release of PostgreSQL?"
specstream search "open source vector databases" --fast --num 20
specstream search "central bank rate decision" --news --country us --json
specstream search "PostgreSQL 18 release notes logical replication" --passages
```

The Search API answers from the live web and prints the answer, the page it stands on, and the sources. The default search costs $5 per 1,000 searches of up to 10 results; `--fast` costs $1 per 1,000. `--passages` reads the pages and prints under each source the passages closest to the question, so an agent answers without opening a page; `--compact` prints one best snippet per source instead.

## Read pages

```sh
specstream read https://www.postgresql.org/docs/current/release.html > release.md
specstream read https://example.com/a.pdf https://example.com/b --format text
```

The Extract API reads up to 20 addresses a call (web pages, PDF, Word and Excel) and prints each one's main text as Markdown or plain text, at $0.80 per 1,000 pages. A page with no text is free. One address prints as its text alone, so it pipes into a file.

## Deep Search

Deep Search builds a complete list: every match, with the same facts on each row and a source on every value. It is priced before it runs, and nothing starts until you approve the maximum.

```sh
specstream deep "Open-source document-signing tools I can self-host. Include the license and latest release." --results 25
#   Up to 25 results cost at most $3.75. You pay only for results delivered.
#   To start it:
#     specstream deep approve <quote_id> --max-cents 375

specstream deep approve <quote_id> --max-cents 375
specstream deep status <find_id>
specstream deep rows <find_id> --all > rows.jsonl
```

`deep approve` starts the work only when `--max-cents` equals the quote's own maximum. It prints a request key before it calls; if the answer is lost, run the same command with `--key <that key>` and you will not pay twice. A price lasts 30 minutes.

## Options

- `--json` prints the API's JSON for any command.
- `--api-key <key>` instead of `SPECSTREAM_API_KEY`.
- `--base-url <url>` or `SPECSTREAM_BASE_URL` instead of `https://api.specstream.ai`.
- Exit codes: 0 done, 1 the API refused or nothing was read, 2 the command was not understood or no key was given.

The command sends your requests to the SpecStream API and nowhere else. It writes no file and keeps no state.

## Moving off Google Custom Search

Google ends its Custom Search JSON API for existing customers on January 1, 2027. SpecStream answers the same call in Google's shape, so the move is one line: change the base address from `https://www.googleapis.com` to `https://api.specstream.ai`.

```bash
curl "https://api.specstream.ai/customsearch/v1?key=$SPECSTREAM_API_KEY&q=open+source+vector+databases&num=10"
```

`items[].title`, `link`, `snippet` and `displayLink` come back as before. `cx` is accepted and not needed. Each call runs on the fast tier at $1 per 1,000, and the Extract API reads the pages at $0.80 per 1,000. Guide: [specstream.ai/migrate/google-custom-search](https://specstream.ai/migrate/google-custom-search). Test your own query side by side first: [Google CSE migrator](https://specstream.ai/tools/google-cse-migrator).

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

## Pricing

New accounts start with $2 of credit, enough for 2,000 fast searches, no card. The Search API costs $5 per 1,000 searches of up to 10 results, or $1 on the fast tier, and the Extract API $0.80 per 1,000 pages. In Deep Search, a delivered result costs 5 cents, 15 cents or $1 depending on how many facts it carries. See [pricing](https://specstream.ai/pricing).

## Links

- [Search API](https://specstream.ai/docs/search-api), [Extract API](https://specstream.ai/docs/extract-api) and [API docs](https://specstream.ai/docs/api)
- [Source and issues](https://github.com/specstream/specstream-tools)
- [TypeScript client](https://www.npmjs.com/package/@specstream/sdk) and [Python client](https://pypi.org/project/specstream-client/)
- Support: support@specstream.ai

MIT license.

## More from SpecStream

- **Ready lists first.** The hosted [MCP server](https://specstream.ai/docs/mcp) has `find_ready_list`: it finds a list SpecStream already keeps current (companies, places or records) at no charge, before you pay for a new find. The newest 100 rows of a ready list are $15, tax included. Browse them in the [Dataset Finder](https://specstream.ai/tools/dataset-finder) or the [Hugging Face Space](https://huggingface.co/spaces/SpecStreamAI/global-b2b-dataset-finder).
- **Drop in search routes.** Change one base address and keep your code: Google Custom Search JSON API (Google ends it for existing customers on January 1, 2027), Exa, SerpApi (`google`, `google_news`, `google_images` and `bing_images` engines), Tavily, Brave Search, Firecrawl and Bing Web Search v7. Guides at [specstream.ai/migrate](https://specstream.ai/migrate).
- **Prices.** $1 per 1,000 fast searches, $5 per 1,000 default searches, $0.80 per 1,000 pages read, $4 per 1,000 backlink lookups and $0.50 per 1,000 authority checks. The [Search Pack](https://specstream.ai/deals#packs) is 80,000 fast searches for $49. A top up of $1,000 or more adds 20%, so $1,000 buys $1,200 of credit. The Pro Pass is $49 a month with $49 of API credit and 5,000 ready list rows. New accounts start with $2 of credit, no card.
- **GitHub Marketplace.** [DORA Subprocessor Check](https://github.com/marketplace/actions/specstream-dora-subprocessor-check) and [Backlink and Authority Check](https://github.com/marketplace/actions/specstream-backlink-and-authority-check).
- **Open data on Zenodo.** [SaaS AI subprocessors](https://doi.org/10.5281/zenodo.24808877), [US chain store locations](https://doi.org/10.5281/zenodo.24808908), [industrial manufacturers and B2B suppliers](https://doi.org/10.5281/zenodo.24808956) and [US federal expiring contracts with EU and UK tenders](https://doi.org/10.5281/zenodo.24808928).
- **For agents.** The [AI catalog](https://specstream.ai/.well-known/ai-catalog.json) points agents to the MCP server card, the A2A agent card, the OpenAPI document, x402 and llms.txt.
