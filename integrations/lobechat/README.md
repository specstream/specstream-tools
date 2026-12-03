# SpecStream plugin for LobeChat (plugin index)

Five functions for LobeChat: `searchWeb` (compact live web search), `readPages` (page text, or only the passages that answer a question), `domainAuthority`, `backlinks` (223.9M scored domains) and `doraSubprocessors` (EU DORA B_05.01 and B_05.02 rows with GLEIF LEIs).

## How it connects

The manifest points to `openapi.json`. LobeChat's plugin gateway (chat-plugins-gateway `src/gateway.ts`, `callOpenAPI`) passes the user's plugin settings to swagger-client as `authorizations`. The setting is named `bearerAuth`, the same as the OpenAPI security scheme, so each call goes straight to `https://api.specstream.ai` with `Authorization: Bearer <the user's key>`. There is no proxy to run.

## Files

- `manifest.json`: the plugin manifest (identifier `specstream`, settings `bearerAuth`, `api` mirrors the OpenAPI operations).
- `openapi.json`: the five operations, server `https://api.specstream.ai`, `bearerAuth` http bearer.
- `index-entry/specstream.json`: the entry for `lobehub/lobe-chat-plugins` at `src/specstream.json`.

## Before the index PR

`manifest.json` and `openapi.json` must be served at the URLs the entry names:
`https://raw.githubusercontent.com/specstream/specstream-tools/main/integrations/lobechat/manifest.json` and `.../openapi.json`.
Commit both files to `specstream/specstream-tools` under `integrations/lobechat/` first (the repo is public, the folder does not exist yet).

## Checks run (no network, no key)

- `tests/validate_lobechat.cjs`: manifest against `pluginManifestSchema`, entry against `pluginMetaSchema` (the check `scripts/check.ts` runs in the index repo), each api against `pluginApiSchema`, api names equal operationIds, setting name equals the security scheme, category in the index list.
- `tests/lobechat_gateway_requests.mjs`: builds each request with swagger-client as the gateway does; every one goes to `https://api.specstream.ai/v1/...` with `Authorization: Bearer <key>`.
