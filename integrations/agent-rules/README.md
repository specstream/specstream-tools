# Zero Token Tax live web kit: SpecStream MCP and rules for Cursor, Claude Code, Windsurf and VS Code

Give your coding agent the live web, 223.9M scored domains of backlink data and EU DORA vendor rows, without flooding its context. One remote MCP server plus a rules file that tells the agent to ask for small replies.

**Why the rules matter.** Most of a search bill is the model reading the results. The rules make the agent ask for one best matching passage per source (`compact`) and read only the parts of a page that answer its question (`query`), instead of whole pages.

## 1. Get a key

Create one at https://specstream.ai (Agents and API keys) and export it:

```bash
export SPECSTREAM_API_KEY=ss_live_...   # never commit it
```

Prefer no key in files? Every client below also works with the URL alone: it opens a SpecStream sign in (OAuth) on first use.

## 2. Add the server and the rules

| Client | Server config | Rules |
|---|---|---|
| Cursor | copy `cursor/.cursor/mcp.json` to your project (or `~/.cursor/mcp.json`) | copy `cursor/.cursor/rules/specstream-live-web.mdc` |
| Claude Code | `claude mcp add --transport http specstream https://api.specstream.ai/mcp --header "Authorization: Bearer $SPECSTREAM_API_KEY"`, or copy `claude-code/.mcp.json` to the project root | append `claude-code/CLAUDE.md` to your `CLAUDE.md` |
| Windsurf | merge `windsurf/mcp_config.json` into `~/.codeium/windsurf/mcp_config.json`; it signs in with OAuth on first use. To use a key instead, add `"headers": {"Authorization": "Bearer <your key>"}` in that home file (Windsurf documents no env interpolation for headers, so never put this file in a repo) | copy `windsurf/.windsurf/rules/specstream-live-web.md` |
| VS Code (Copilot agent mode) | copy `vscode/.vscode/mcp.json` (asks for the key once) | use `AGENTS.md` |
| Codex, Zed, others | URL `https://api.specstream.ai/mcp`, Streamable HTTP, header `Authorization: Bearer <key>` | `AGENTS.md` |

## 3. What the agent can now do

| Ask | Tool it uses | Price |
|---|---|---|
| "What changed in Next.js 16 caching?" | `search_web` with `compact: true` | $5 per 1,000 searches |
| "Just give me the links" | `search_web` with `speed: "fast"` | $1 per 1,000 searches |
| "Read these 3 URLs and tell me the rate limits" | `read_pages` with `query` | $0.80 per 1,000 pages |
| "Compare the domain authority of these 40 competitors" | `check_domain_authority` | $0.0005 a call up to 10 domains, $0.002 up to 100 |
| "Who links to linear.app?" | `get_backlinks` | $0.004 a call |
| "List Stripe's subprocessors for our DORA register" | `get_dora_subprocessors` | $0.05 a vendor found; not found is free |
| "Build a list of 200 dental clinics in Texas with emails" | `compile`, `quote_new_list`, then `run_new_list` only after you approve the price | 5¢, 15¢ or $1 a row |

Nothing that builds a list runs until you approve the quoted maximum. The rules forbid the agent from approving on its own.

## Files

```
AGENTS.md                                   rules for any agent that reads AGENTS.md
cursor/.cursor/mcp.json                     Cursor server config (env interpolation)
cursor/.cursor/rules/specstream-live-web.mdc  Cursor project rule, always applied
claude-code/.mcp.json                       Claude Code project server config
claude-code/CLAUDE.md                       rules block for CLAUDE.md
windsurf/mcp_config.json                    Windsurf server config
windsurf/.windsurf/rules/specstream-live-web.md  Windsurf rule, always on
vscode/.vscode/mcp.json                     VS Code server config with a key prompt
```

Every tool and parameter name in the rules was checked against the server's live `tools/list` on Dec 3, 2026.
