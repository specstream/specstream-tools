"""Link Graph and EU DORA methods: exact paths, query names and answer shapes."""

from __future__ import annotations

import io
import json
import unittest
from typing import Any
from urllib.parse import parse_qs, urlsplit

from specstream_client.client import Client, SpecstreamError


class _Response:
    def __init__(self, body: bytes, status: int = 200) -> None:
        self.status = status
        self._buf = io.BytesIO(body)

    def read(self) -> bytes:
        return self._buf.read()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None


def _recorder(body: Any, *, raw: bool = False):
    seen: list[Any] = []

    def opener(req, timeout):
        seen.append(req)
        if raw:
            return _Response(body if isinstance(body, bytes) else json.dumps(body).encode())
        return _Response(json.dumps({"data": body}).encode())

    return seen, opener


def _split(req) -> tuple[str, str, dict[str, list[str]]]:
    parts = urlsplit(req.full_url)
    return req.get_method(), parts.path, parse_qs(parts.query)


class LinkGraphTests(unittest.TestCase):
    def test_authority_joins_domains(self):
        seen, opener = _recorder({"results": [{"domain": "stripe.com", "authority": 91}]})
        out = Client("k", opener=opener).authority(["stripe.com", "adyen.com"])
        self.assertEqual(out["results"][0]["authority"], 91)
        method, path, query = _split(seen[0])
        self.assertEqual((method, path), ("GET", "/v1/authority"))
        self.assertEqual(query, {"domains": ["stripe.com,adyen.com"]})
        self.assertIsNone(seen[0].data)

    def test_authority_accepts_comma_string_and_refuses_empty(self):
        seen, opener = _recorder({"results": []})
        Client("k", opener=opener).authority("stripe.com, adyen.com")
        self.assertEqual(_split(seen[0])[2], {"domains": ["stripe.com,adyen.com"]})
        with self.assertRaises(ValueError):
            Client("k", opener=opener).authority([" ", ""])

    def test_backlinks_sends_target_and_limit(self):
        seen, opener = _recorder({"referring_domains": []})
        Client("k", opener=opener).backlinks("stripe.com", limit=20, direction="outbound")
        method, path, query = _split(seen[0])
        self.assertEqual((method, path), ("GET", "/v1/backlinks"))
        self.assertEqual(
            query, {"target": ["stripe.com"], "limit": ["20"], "direction": ["outbound"]}
        )

    def test_anchors_and_site_intel(self):
        seen, opener = _recorder({"ok": True})
        client = Client("k", opener=opener)
        client.anchors("stripe.com")
        client.site_intel("stripe.com")
        self.assertEqual(
            _split(seen[0])[1:], ("/v1/anchors", {"target": ["stripe.com"], "limit": ["50"]})
        )
        self.assertEqual(_split(seen[1])[1:], ("/v1/site-intel", {"domain": ["stripe.com"]}))


class DoraTests(unittest.TestCase):
    def test_json_answer_is_returned_whole(self):
        answer = {"ok": True, "subprocessors_count": 1, "rows": [{"subprocessor_name": "AWS"}]}
        seen, opener = _recorder(answer, raw=True)
        out = Client("k", opener=opener).dora_subprocessors("stripe.com")
        self.assertEqual(out, answer)
        method, path, query = _split(seen[0])
        self.assertEqual((method, path), ("GET", "/v1/data/dora/subprocessors"))
        self.assertEqual(query, {"domain": ["stripe.com"], "format": ["json"]})

    def test_csv_returns_text(self):
        csv_body = b"provider_domain,provider_legal_name\nstripe.com,Stripe\n"
        seen, opener = _recorder(csv_body, raw=True)
        out = Client("k", opener=opener).dora_subprocessors("stripe.com", format="csv")
        self.assertTrue(out.startswith("provider_domain,"))
        self.assertEqual(_split(seen[0])[2]["format"], ["roi_csv"])

    def test_not_ok_raises(self):
        _, opener = _recorder({"ok": False, "error": {"code": "domain_not_found"}}, raw=True)
        with self.assertRaises(SpecstreamError):
            Client("k", opener=opener).dora_subprocessors("nothing.example")


if __name__ == "__main__":
    unittest.main()
