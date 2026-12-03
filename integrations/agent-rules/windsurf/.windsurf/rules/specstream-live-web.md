---
trigger: always_on
description: Live web search, page reading, backlinks and DORA vendor data through the SpecStream MCP server, with small replies
---

# Live web through SpecStream (low token)

Use the `specstream` MCP server for anything that depends on the web as it is today: current versions, docs, prices, news, error messages, people, companies, links between sites. Do not answer those from memory.

## Pick the smallest tool that answers

| Need | Tool | Settings that keep the reply small |
|---|---|---|
| A fact, a doc page, an error message | `search_web` | `compact: true`, `num: 5`. One best matching passage per source, no page dumps. |
| Just the links (to read next) | `search_web` | `speed: "fast"`, `num: 5`. Titles and snippets in about a second. |
| Text of known URLs | `read_pages` | Always pass `query` with the question; set `max_chars` (2000 is plenty for most answers). Never pull whole pages to find one line. |
| How strong a site is | `check_domain_authority` | Batch up to 100 domains in one call. |
| Who links to a site | `get_backlinks` | `limit: 20`, `mode: "domains"`. Add `get_anchor_texts` only if anchors matter. |
| An ICT vendor's subprocessors (EU DORA, B_05.01 and B_05.02) | `get_dora_subprocessors` | One vendor domain. "Not found" means no tracked list and costs nothing. |
| A full list or table (every match, many rows) | `compile`, then `quote_new_list` | Show the user how `compile` read the request and the quoted maximum. See the spending rule. |

## Rules

1. Search before you guess. If a library, API or price may have changed since your training data, run `search_web` first.
2. Cite. Every fact taken from the web gets its source URL in the answer.
3. Keep context small. Prefer `compact: true` and `read_pages` with a `query` over full page text. Do not repeat a search you already ran in this session.
4. Spending rule: the `run_*` tools (`run_new_list`, `run_more_results`, `run_more_facts`, `run_refresh`, `run_imported_list`; `authorize_capacity_work` on the claude.ai connector) spend money. Call one only after the user has read the quote and said yes to that exact maximum, and pass that amount as `confirm_max_cents`. Never approve on your own. Quoting is free.
5. Never print or commit an API key. The key lives in the `SPECSTREAM_API_KEY` environment variable.
