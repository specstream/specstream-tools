"""
title: SpecStream Low Token Web Search
author: SpecStream
author_url: https://specstream.ai
git_url: https://github.com/specstream/specstream-tools
description: Search the live web and read pages with a small reply: one best matching passage per result, and only the parts of a page that answer your question. Every result carries its source.
required_open_webui_version: 0.6.31
version: 1.0.0
license: MIT
"""

import asyncio
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Optional

from pydantic import BaseModel, Field

BASE_URL = "https://api.specstream.ai"
USER_AGENT = "specstream-open-webui-search-extract/1.0.0"


def _message(status: int, text: str) -> str:
    """The API's own error message, or the HTTP status when there is none."""
    try:
        body = json.loads(text)
    except ValueError:
        body = {}
    error = body.get("error") if isinstance(body, dict) else None
    if isinstance(error, dict) and error.get("message"):
        return str(error["message"])
    return f"SpecStream answered HTTP {status}."


def _call(api_key: str, method: str, path: str, body: Optional[dict] = None, timeout: int = 60) -> dict:
    """One HTTPS call to the SpecStream API. Returns the reply's data object."""
    if not api_key:
        raise RuntimeError("Add your SpecStream API key in this tool's Valves. Create one under Agents and API keys at specstream.ai.")
    request = urllib.request.Request(
        BASE_URL + path,
        data=None if body is None else json.dumps(body).encode("utf-8"),
        method=method,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", "replace") if exc.fp else ""
        raise RuntimeError(_message(exc.code, text)) from None
    except (urllib.error.URLError, OSError, ValueError):
        raise RuntimeError("Could not reach SpecStream. Try again in a moment.") from None
    if not isinstance(payload, dict):
        raise RuntimeError("SpecStream sent a reply this tool cannot read.")
    data = payload.get("data")
    return data if isinstance(data, dict) else payload


async def _status(emitter: Any, text: str, done: bool = False) -> None:
    if emitter:
        await emitter({"type": "status", "data": {"description": text, "done": done}})


async def _cite(emitter: Any, url: str, title: str, text: str) -> None:
    if emitter and url:
        await emitter({
            "type": "citation",
            "data": {
                "document": [text or title or url],
                "metadata": [{"source": url}],
                "source": {"name": title or url, "url": url},
            },
        })


def _urls(raw: str) -> list:
    seen = []
    for part in str(raw or "").replace("\n", " ").replace(",", " ").split():
        url = part.strip().strip("<>\"'")
        if url.startswith(("http://", "https://")) and url not in seen:
            seen.append(url)
    return seen[:20]


class Tools:
    class Valves(BaseModel):
        api_key: str = Field(
            default="",
            description="SpecStream API key for everyone on this server. Create one under Agents and API keys at specstream.ai.",
            json_schema_extra={"input": {"type": "password"}},
        )
        max_results: int = Field(default=5, description="Results per search, 1 to 20.")
        passage_chars: int = Field(default=1500, description="Most characters kept from each search result, 200 to 10000.")
        page_chars: int = Field(default=4000, description="Most characters kept from each page when a question is given, 100 to 100000.")
        fast_mode: bool = Field(default=False, description="On: titles and engine snippets only, in about a second, at the fast search price. Off: one passage read from each page.")

    class UserValves(BaseModel):
        api_key: str = Field(
            default="",
            description="Your own SpecStream API key. When set, it is used instead of the server key.",
            json_schema_extra={"input": {"type": "password"}},
        )

    def __init__(self):
        self.valves = self.Valves()
        self.citation = False

    def _key(self, user: Optional[dict]) -> str:
        valves = (user or {}).get("valves")
        own = getattr(valves, "api_key", "") if valves is not None else ""
        return (own or self.valves.api_key or "").strip()

    async def search_web(
        self,
        query: str,
        max_results: Optional[int] = None,
        __user__: Optional[dict] = None,
        __event_emitter__: Any = None,
    ) -> str:
        """
        Search the live web and return the best results, each with its title, link, date when known and one short passage that matches the query. Use it for current facts, news, prices, documentation and anything after the model's training data.

        :param query: What to search for, in plain words. Operators such as site:example.com or after:2026 are allowed.
        :param max_results: How many results to return, 1 to 20. Leave empty for the default.
        """
        num = max(1, min(20, int(max_results or self.valves.max_results or 5)))
        params = {"q": query.strip(), "num": num}
        if self.valves.fast_mode:
            params["speed"] = "fast"
        else:
            params["compact"] = "true"
            params["source_max_chars"] = max(200, min(10000, int(self.valves.passage_chars or 1500)))
        try:
            if not params["q"]:
                raise RuntimeError("Give a search query.")
            await _status(__event_emitter__, f"Searching the web for {params['q']}")
            data = await asyncio.to_thread(
                _call, self._key(__user__), "GET", "/v1/web-search?" + urllib.parse.urlencode(params), None, 45
            )
            results = []
            for source in data.get("sources") or []:
                url = source.get("url")
                if not url:
                    continue
                text = source.get("snippet") or " ".join(source.get("highlights") or [])
                results.append({
                    "title": source.get("title") or "",
                    "url": url,
                    "published": source.get("published"),
                    "text": text,
                })
                await _cite(__event_emitter__, url, source.get("title") or "", text)
            await _status(__event_emitter__, f"Found {len(results)} results", True)
            return json.dumps({"query": data.get("query") or params["q"], "results": results}, ensure_ascii=False)
        except RuntimeError as exc:
            await _status(__event_emitter__, "Search failed", True)
            return json.dumps({"error": str(exc)})

    async def read_pages(
        self,
        urls: str,
        question: str = "",
        __user__: Optional[dict] = None,
        __event_emitter__: Any = None,
    ) -> str:
        """
        Read up to 20 web pages, PDFs or documents and return their main text as markdown. With a question, only the passages of each page that answer it come back, which keeps the reply short.

        :param urls: One or more full page addresses starting with http or https, separated by spaces, commas or new lines.
        :param question: Optional. The question the pages should answer. When given, each page returns only its matching passages.
        """
        targets = _urls(urls)
        body: dict = {"urls": targets, "format": "markdown"}
        if question and question.strip():
            body["query"] = question.strip()
            body["max_chars"] = max(100, min(100000, int(self.valves.page_chars or 4000)))
        try:
            if not targets:
                raise RuntimeError("Give at least one page address that starts with http or https.")
            await _status(__event_emitter__, f"Reading {len(targets)} page{'s' if len(targets) != 1 else ''}")
            data = await asyncio.to_thread(_call, self._key(__user__), "POST", "/v1/extract", body, 90)
            pages = []
            for page in data.get("results") or []:
                if page.get("status") == "ok":
                    pages.append({
                        "url": page.get("final_url") or page.get("url"),
                        "title": page.get("title") or "",
                        "published": page.get("published"),
                        "text": page.get("text") or "",
                        "truncated": bool(page.get("text_truncated")),
                    })
                    await _cite(__event_emitter__, page.get("final_url") or page.get("url") or "", page.get("title") or "", (page.get("text") or "")[:1200])
                else:
                    pages.append({"url": page.get("url"), "status": page.get("status"), "reason": page.get("reason") or "No text on this page."})
            read = sum(1 for p in pages if "text" in p)
            await _status(__event_emitter__, f"Read {read} of {len(targets)} pages", True)
            return json.dumps({"pages": pages}, ensure_ascii=False)
        except RuntimeError as exc:
            await _status(__event_emitter__, "Reading failed", True)
            return json.dumps({"error": str(exc)})
