# specstream-mcp-stdio

A stdio proxy for the [SpecStream](https://specstream.ai) MCP server at `https://api.specstream.ai/mcp`. Use it with clients that only start local servers, such as Zed, Cline and Continue. Clients that connect to a remote URL do not need it.

The proxy forwards to the same Streamable HTTP service that remote clients use, so your agent works on your account: the same balance, permissions and spending limits you have.

## Install

Python 3.12 or newer. The package has no dependencies.

```sh
pip install specstream-mcp-stdio
```

The command is `specstream-mcp-stdio`. In a GUI client, use its absolute path if the environment it was installed into is not on `PATH`.

Create an API key under **Agents & API** in your SpecStream workspace. Set `SPECSTREAM_API_KEY` in the private environment of the client, outside prompts and shared configuration. `SPECSTREAM_MCP_URL` is an optional endpoint override.

A free account comes with $2 of credit, enough for 2,000 fast searches or 2,500 pages, and needs no card: [specstream.ai](https://specstream.ai/signup).

## Client configuration

For clients that take an `mcpServers` entry:

```json
{
  "mcpServers": {
    "specstream": {
      "command": "specstream-mcp-stdio",
      "args": [],
      "env": { "SPECSTREAM_MCP_URL": "https://api.specstream.ai/mcp" }
    }
  }
}
```

Zed uses `context_servers` with the same fields. Continue takes a YAML file:

```yaml
name: SpecStream
version: 1.0.0
schema: v1
mcpServers:
  - name: specstream
    type: stdio
    command: specstream-mcp-stdio
    args: []
    env:
      SPECSTREAM_MCP_URL: https://api.specstream.ai/mcp
      SPECSTREAM_API_KEY: ${{ secrets.SPECSTREAM_API_KEY }}
```

### Tool presets

Set `SPECSTREAM_MCP_TOOLS` to list only the tools a job needs: `search`, `extract`, `research`, `links`, `dora`, `browser` or `lists`, or several joined by commas. The `--tools` flag does the same, and `?tools=` on `SPECSTREAM_MCP_URL` works too.

Claude Desktop and Cursor: `"env": { "SPECSTREAM_MCP_TOOLS": "search" }`

Claude Code: `claude mcp add specstream -e SPECSTREAM_MCP_TOOLS=links -- uvx specstream-mcp-stdio`

Any client with args: `"args": ["--tools", "dora"]`

## Use the tools

Reconnect your client and list the tools. They cover the Search API, Extract API, Deep Search, the link graph and EU DORA data.

### Search API and Extract API

| Product | Tool | Input | Price |
|---|---|---|---|
| Search API | `search_web` | `q`: the question in everyday words, in any language, up to 2,000 characters | $5 per 1,000 searches, $1 per 1,000 with `speed=fast` |
| Extract API | `read_pages` | `urls`: 1 to 20 URLs. `format`: `markdown` (the default) or `text` | $0.80 per 1,000 pages |

Each call takes its price from your balance and needs no quote or approval.

The Search API is the most accurate web search API in the world ([benchmarks](https://specstream.ai/benchmarks)) and answers from the live web in a few seconds. The Extract API reads web pages, PDF, Word and Excel and returns each one's main text. A page with no text is free.

```json
{ "name": "search_web", "arguments": { "q": "What is the latest stable release of PostgreSQL?" } }
{ "name": "read_pages", "arguments": { "urls": ["https://www.postgresql.org/docs/release/"], "format": "markdown" } }
```

### Link graph and EU DORA data

| Tool | Input | Price |
|---|---|---|
| `check_domain_authority` | up to 100 domains: authority score (0 to 100), global rank, referring domains, outbound hosts | $0.0005 a call for 1 to 10 domains, $0.002 for 11 to 100 |
| `get_backlinks` | a domain or page URL: referring domains, top linking pages, anchors, inbound or outbound | $0.004 a call |
| `get_dora_subprocessors` | a vendor domain: its sub-processors as EU DORA Register of Information rows (`B_05.01`, `B_05.02`) with GLEIF LEIs | $0.05 a found vendor, free when none is tracked |

Both link tools answer from SpecStream's own web index with no live crawl. Set `SPECSTREAM_MCP_TOOLS=links` to list only the link graph tools.

### Deep Search

Ask in plain words. Get every match on the live web, in structured rows, priced per row. Start with `compile` to read a request, or `list_specs` and `list_projects` to find saved work.

A new run goes `quote_capacity_work`, then `authorize_capacity_work` with the quote ID and hash, the approved maximum in `confirm_max_cents` and a stable request key. Reading saved results does not start more paid work. See the [agent guide](https://specstream.ai/docs/mcp).

## Connection problems

The proxy needs the endpoint and a valid key. If it cannot connect, check the client's environment and the key's permissions. Keep TLS verification on.

Protocol messages use stdin and stdout; diagnostics use stderr. The proxy keeps the negotiated HTTP session and does not follow redirects with credentials.

Source and issues: [github.com/specstream/specstream-tools](https://github.com/specstream/specstream-tools). MIT license.

## More from SpecStream

- **Ready lists first.** The hosted [MCP server](https://specstream.ai/docs/mcp) has `find_ready_list`: it finds a list SpecStream already keeps current (companies, places or records) at no charge, before you pay for a new find. The newest 100 rows of a ready list are $15, tax included. Browse them in the [Dataset Finder](https://specstream.ai/tools/dataset-finder) or the [Hugging Face Space](https://huggingface.co/spaces/SpecStreamAI/global-b2b-dataset-finder).
- **Drop in search routes.** Change one base address and keep your code: Google Custom Search JSON API (Google ends it for existing customers on January 1, 2027), Exa, SerpApi (`google`, `google_news`, `google_images` and `bing_images` engines), Tavily, Brave Search, Firecrawl and Bing Web Search v7. Guides at [specstream.ai/migrate](https://specstream.ai/migrate).
- **Prices.** $1 per 1,000 fast searches, $5 per 1,000 default searches, $0.80 per 1,000 pages read, $4 per 1,000 backlink lookups and $0.50 per 1,000 authority checks. The [Search Pack](https://specstream.ai/deals#packs) is 80,000 fast searches for $49. A top up of $1,000 or more adds 20%, so $1,000 buys $1,200 of credit. The Pro Pass is $49 a month with $49 of API credit and 5,000 ready list rows. New accounts start with $2 of credit, no card.
- **GitHub Marketplace.** [DORA Subprocessor Check](https://github.com/marketplace/actions/specstream-dora-subprocessor-check) and [Backlink and Authority Check](https://github.com/marketplace/actions/specstream-backlink-and-authority-check).
- **Open data on Zenodo.** [SaaS AI subprocessors](https://doi.org/10.5281/zenodo.24808877), [US chain store locations](https://doi.org/10.5281/zenodo.24808908), [industrial manufacturers and B2B suppliers](https://doi.org/10.5281/zenodo.24808956) and [US federal expiring contracts with EU and UK tenders](https://doi.org/10.5281/zenodo.24808928).
- **For agents.** The [AI catalog](https://specstream.ai/.well-known/ai-catalog.json) points agents to the MCP server card, the A2A agent card, the OpenAPI document, x402 and llms.txt.
