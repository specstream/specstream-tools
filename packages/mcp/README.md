# @specstream/mcp

SpecStream is the live web data engine. One platform to build, search, extract, enrich, map, and monitor data across the entire web.

This package runs SpecStream as a local stdio MCP server. Claude Desktop, Cursor, Windsurf, Cline, Zed, Continue and any other MCP client start it with `npx -y @specstream/mcp`, and it connects to `https://api.specstream.ai/mcp` with no other dependencies.

## Quick start

1. Create an API key under **Agents & API** at [specstream.ai/workspace](https://specstream.ai/workspace). A new account gets $2 of credit with no card, enough for 2,000 fast searches.
2. Add SpecStream to your MCP client configuration:

```json
{
  "mcpServers": {
    "specstream": {
      "command": "npx",
      "args": ["-y", "@specstream/mcp"],
      "env": {
        "SPECSTREAM_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

Without a key the server still lists every tool, so clients and registries can read them, and a tool call explains how to get a key.

## The three products

* **Search API (`search_web`)**: the most accurate web search API in the world ([scores and method](https://specstream.ai/benchmarks)). $5 per 1,000 searches of up to 10 results, or $1 per 1,000 on the fast tier.
* **Extract API (`read_pages`)**: clean Markdown or text from up to 20 URLs per call, web pages, PDF, Word and Excel files included. $0.80 per 1,000 pages, and a page with no text is not charged.
* **Deep Search (`compile`, `quote_capacity_work`, `authorize_capacity_work`)**: describe the data in plain words, read the quote with its maximum before anything runs, and receive structured rows with a source URL on each value.

The full list of 143 tools is in `tools.json`, including domain authority, backlinks, EU DORA subprocessors with their LEIs, ready lists and research reports.

## Environment variables

* `SPECSTREAM_API_KEY`: your SpecStream API key, required to run tools.
* `SPECSTREAM_MCP_URL`: optional endpoint override, `https://api.specstream.ai/mcp` by default.

## License

MIT. Source and issues: [github.com/specstream/specstream-tools](https://github.com/specstream/specstream-tools).
