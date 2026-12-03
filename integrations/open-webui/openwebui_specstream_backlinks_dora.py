"""
title: SpecStream Link Graph and DORA Vendors
author: SpecStream
author_url: https://specstream.ai
git_url: https://github.com/specstream/specstream-tools
description: Domain authority, referring domains and anchor texts from a web link graph, plus the published subprocessors of an ICT vendor as EU DORA register rows with GLEIF LEIs.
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
USER_AGENT = "specstream-open-webui-linkgraph-dora/1.0.0"


class _Refused(RuntimeError):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status, self.code = status, code


def _call(api_key: str, path: str, timeout: int = 45) -> dict:
    """One GET to the SpecStream API. Returns the reply body (the data object when wrapped)."""
    if not api_key:
        raise _Refused(401, "missing_api_key", "Add your SpecStream API key in this tool's Valves. Create one under Agents and API keys at specstream.ai.")
    request = urllib.request.Request(
        BASE_URL + path,
        method="GET",
        headers={"Authorization": f"Bearer {api_key}", "Accept": "application/json", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", "replace") if exc.fp else ""
        try:
            error = (json.loads(text) or {}).get("error") or {}
        except (ValueError, AttributeError):
            error = {}
        error = error if isinstance(error, dict) else {}
        raise _Refused(exc.code, str(error.get("code") or ""), str(error.get("message") or f"SpecStream answered HTTP {exc.code}.")) from None
    except (urllib.error.URLError, OSError, ValueError):
        raise _Refused(0, "unreachable", "Could not reach SpecStream. Try again in a moment.") from None
    if not isinstance(payload, dict):
        raise _Refused(0, "bad_reply", "SpecStream sent a reply this tool cannot read.")
    data = payload.get("data")
    return data if isinstance(data, dict) else payload


def _domain(raw: str) -> str:
    text = str(raw or "").strip().lower()
    for prefix in ("https://", "http://"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    text = text.split("/")[0]
    return text[4:] if text.startswith("www.") else text


async def _status(emitter: Any, text: str, done: bool = False) -> None:
    if emitter:
        await emitter({"type": "status", "data": {"description": text, "done": done}})


class Tools:
    class Valves(BaseModel):
        api_key: str = Field(
            default="",
            description="SpecStream API key for everyone on this server. Create one under Agents and API keys at specstream.ai.",
            json_schema_extra={"input": {"type": "password"}},
        )
        max_rows: int = Field(default=25, description="Most referring domains returned by one lookup, 1 to 100.")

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

    async def domain_authority(
        self,
        domains: str,
        __user__: Optional[dict] = None,
        __event_emitter__: Any = None,
    ) -> str:
        """
        Score up to 100 domains: domain authority from 0 to 100, estimated global rank, number of referring domains and number of outbound hosts. Use it to compare sites or judge how strong a site is.

        :param domains: One domain or several separated by commas or spaces, for example stripe.com, adyen.com.
        """
        names = []
        for part in str(domains or "").replace(",", " ").split():
            name = _domain(part)
            if name and "." in name and name not in names:
                names.append(name)
        names = names[:100]
        if not names:
            return json.dumps({"error": "Give at least one domain, such as stripe.com."})
        try:
            await _status(__event_emitter__, f"Scoring {len(names)} domain{'s' if len(names) != 1 else ''}")
            data = await asyncio.to_thread(_call, self._key(__user__), "/v1/authority?" + urllib.parse.urlencode({"domains": ",".join(names)}))
            rows = [
                {k: r.get(k) for k in ("domain", "known", "domain_authority", "global_rank", "referring_domains", "outbound_hosts")}
                for r in (data.get("results") or [])
            ]
            rows.sort(key=lambda r: -(r.get("domain_authority") or 0))
            await _status(__event_emitter__, "Scores read", True)
            return json.dumps({"results": rows}, ensure_ascii=False)
        except _Refused as exc:
            await _status(__event_emitter__, "Scoring failed", True)
            return json.dumps({"error": str(exc)})

    async def backlinks(
        self,
        target: str,
        direction: str = "inbound",
        __user__: Optional[dict] = None,
        __event_emitter__: Any = None,
    ) -> str:
        """
        List the sites that link to a domain or page, strongest first, with link counts and the most used anchor texts. With direction outbound, list the sites the target links out to instead.

        :param target: A domain such as linear.app, or a full page address.
        :param direction: inbound for sites linking to the target, outbound for sites the target links to.
        """
        raw = str(target or "").strip()
        name = raw if raw.startswith(("http://", "https://")) and "/" in raw[8:].rstrip("/") else _domain(raw)
        if not name or "." not in name:
            return json.dumps({"error": "Give a domain such as linear.app or a full page address."})
        way = "outbound" if str(direction).strip().lower().startswith("out") else "inbound"
        limit = max(1, min(100, int(self.valves.max_rows or 25)))
        query = {"target": name, "mode": "domains", "direction": way, "limit": limit, "sort": "authority"}
        try:
            await _status(__event_emitter__, f"Reading {way} links for {name}")
            data = await asyncio.to_thread(_call, self._key(__user__), "/v1/backlinks?" + urllib.parse.urlencode(query))
            refs = data.get("referring_domains") if way == "inbound" else (data.get("hosts") or data.get("items"))
            out = {
                "target": data.get("target") or name,
                "direction": data.get("direction") or way,
                "authority": data.get("authority"),
                "counts": data.get("counts"),
                "sites": [
                    {k: r.get(k) for k in ("domain", "host", "domain_authority", "pages_to_target", "pages") if r.get(k) is not None}
                    for r in (refs or [])
                ],
                "top_anchors": (data.get("top_anchors") or [])[:10],
            }
            await _status(__event_emitter__, f"Read {len(out['sites'])} sites", True)
            return json.dumps(out, ensure_ascii=False)
        except _Refused as exc:
            await _status(__event_emitter__, "Link lookup failed", True)
            return json.dumps({"error": str(exc)})

    async def dora_subprocessors(
        self,
        vendor_domain: str,
        __user__: Optional[dict] = None,
        __event_emitter__: Any = None,
    ) -> str:
        """
        Get the published subprocessors (fourth parties) of one ICT vendor as EU DORA Register of Information rows for templates B_05.01 and B_05.02: each subprocessor's legal name, LEI from GLEIF, country, processing countries, service and the source list with its check date.

        :param vendor_domain: The vendor's website domain, for example stripe.com or datadoghq.com.
        """
        name = _domain(vendor_domain)
        if not name or "." not in name:
            return json.dumps({"error": "Give the vendor's domain, such as stripe.com."})
        try:
            await _status(__event_emitter__, f"Reading the subprocessor list of {name}")
            data = await asyncio.to_thread(_call, self._key(__user__), "/v1/data/dora/subprocessors?" + urllib.parse.urlencode({"domain": name, "format": "json"}))
            if data.get("ok") is False:
                raise _Refused(0, str((data.get("error") or {}).get("code") or ""), str((data.get("error") or {}).get("message") or "The lookup failed."))
            rows = data.get("rows") or []
            for row in rows:
                if row.get("source_url") and __event_emitter__:
                    await __event_emitter__({
                        "type": "citation",
                        "data": {
                            "document": [f"{row.get('subprocessor_name')}: {row.get('service_scope') or ''}"],
                            "metadata": [{"source": row["source_url"]}],
                            "source": {"name": f"{name} subprocessor list", "url": row["source_url"]},
                        },
                    })
                    break
            await _status(__event_emitter__, f"{len(rows)} subprocessors found", True)
            return json.dumps({
                "vendor": name,
                "regulation": data.get("regulation"),
                "templates": data.get("templates"),
                "provider": data.get("provider"),
                "subprocessors": rows,
            }, ensure_ascii=False)
        except _Refused as exc:
            if exc.status == 404 or exc.code == "domain_not_found":
                await _status(__event_emitter__, "No published list tracked", True)
                return json.dumps({"vendor": name, "subprocessors": [], "note": f"No published subprocessor list is tracked for {name}. Nothing was charged."})
            await _status(__event_emitter__, "Lookup failed", True)
            return json.dumps({"error": str(exc)})
