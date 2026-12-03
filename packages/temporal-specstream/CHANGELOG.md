# Changelog

## 0.1.1 (2026-12-03)

- README: Google Custom Search drop in (`/customsearch/v1`, $1 per 1,000 against Google's $5), the link graph (`/v1/authority`, `/v1/backlinks`) and EU DORA sub-processors (`/v1/data/dora/subprocessors`) on the same key, and what the $2 free credit buys.

## 0.1.0

- `SpecStreamPlugin`: registers the `specstream.web_search` and `specstream.extract` Activities on a Worker.
- A refused request (a bad key, a bad argument, no credit) fails the Activity at once.
  A rate limit, a server error or a network error is left to the Activity's retry policy.
