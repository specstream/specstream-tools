# @specstream/mcp

Official stdio MCP server launcher for [SpecStream](https://specstream.ai), the live web data engine (#1 across 15 public web search and extraction benchmarks).

Use `npx -y @specstream/mcp` with any local MCP client (Claude Desktop, Cursor, Windsurf, Cline, Zed, Continue) to connect directly to `https://api.specstream.ai/mcp` with zero external dependencies.

## Quick start

1. Create an API key under **Agents & API** at [specstream.ai/workspace](https://specstream.ai/workspace). New accounts start with $2 of free credit, no card required (2,000 fast searches at $1/1K).
2. Add `@specstream/mcp` to your MCP client configuration:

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

## Available capabilities

- **Search API (`search_web`)**: Live web search ranked #1 across 15 public benchmarks. $5 per 1,000 default searches or $1 per 1,000 on the fast tier.
- **Extract API (`read_pages`)**: Clean Markdown or plain text from up to 20 URLs per call, including web pages, PDFs, Word, and Excel. $0.80 per 1,000 pages; pages with no text are not charged.
- **Deep Search**: Describe any list or dataset in plain words, review the quote before spending, and receive verified rows with source URLs.

## Environment variables

- `SPECSTREAM_API_KEY`: Your SpecStream Bearer API key (required to execute tools).
- `SPECSTREAM_MCP_URL`: Optional endpoint override (defaults to `https://api.specstream.ai/mcp`).

## License

MIT. Source and issues: [github.com/specstream/specstream-tools](https://github.com/specstream/specstream-tools).
