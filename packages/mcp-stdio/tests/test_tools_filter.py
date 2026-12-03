"""The tools filter reaches the endpoint as ?tools= (URL, --tools or SPECSTREAM_MCP_TOOLS)
and filters the keyless tool list."""

from __future__ import annotations

import io
import json

import pytest
from specstream_mcp_stdio import proxy

BASE = "https://api.specstream.ai/mcp"


def test_url_with_tools_links_is_accepted() -> None:
    assert proxy._mcp_url({"SPECSTREAM_MCP_URL": f"{BASE}?tools=links"}) == f"{BASE}?tools=links"


def test_url_with_comma_list_is_accepted() -> None:
    url = f"{BASE}?tools=search,extract"
    assert proxy._mcp_url({"SPECSTREAM_MCP_URL": url}) == url


def test_env_tools_search_sets_the_query() -> None:
    assert proxy._mcp_url({"SPECSTREAM_MCP_TOOLS": "search"}) == f"{BASE}?tools=search"


def test_flag_wins_over_env_and_url() -> None:
    env = {"SPECSTREAM_MCP_URL": f"{BASE}?tools=links", "SPECSTREAM_MCP_TOOLS": "search"}
    assert proxy._mcp_url(env, "dora") == f"{BASE}?tools=dora"


@pytest.mark.parametrize(
    "argv", [["--tools", "dora"], ["--tools=dora"], ["--ignored", "--tools", "dora"]]
)
def test_tools_flag_dora(argv: list[str]) -> None:
    assert proxy._tools_from_argv(argv) == "dora"
    assert proxy._mcp_url({}, proxy._tools_from_argv(argv)) == f"{BASE}?tools=dora"


def test_main_posts_to_the_flag_preset(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[str] = []

    def fake_post(url, message, **kwargs):
        seen.append(url)
        return 200, {}, {"jsonrpc": "2.0", "id": message["id"], "result": {}}

    monkeypatch.setattr(proxy, "_post_json", fake_post)
    out = io.StringIO()
    code = proxy.main(
        ["--tools", "dora"],
        env={"SPECSTREAM_API_KEY": "sk_test"},
        stdin=io.StringIO('{"jsonrpc":"2.0","id":1,"method":"ping"}\n'),
        stdout=out,
        stderr=io.StringIO(),
    )
    assert code == 0
    assert seen == [f"{BASE}?tools=dora"]


def test_no_tools_keeps_the_default_url() -> None:
    assert proxy._mcp_url({}) == BASE


@pytest.mark.parametrize(
    "url",
    [
        "http://evil.example.com/mcp",
        "http://169.254.169.254/latest/meta-data",
        "https://user:pass@api.specstream.ai/mcp",
        "ftp://api.specstream.ai/mcp",
        "https:///mcp",
        f"{BASE}?tools=links&next=http://evil.example.com",
        f"{BASE}?redirect=http://evil.example.com",
        f"{BASE}?tools=links#frag",
        f"{BASE}?tools=",
        f"{BASE}?tools=../../admin",
        f"{BASE}?tools=links&tools=dora",
    ],
)
def test_invalid_url_is_refused(url: str) -> None:
    with pytest.raises(ValueError):
        proxy._mcp_url({"SPECSTREAM_MCP_URL": url})


@pytest.mark.parametrize("tools", ["", "links&x=1", "links dora", "a/b", "links?x"])
def test_invalid_tools_value_is_refused(tools: str) -> None:
    with pytest.raises(ValueError):
        proxy._mcp_url({}, tools)


def test_main_exits_2_on_bad_host() -> None:
    err = io.StringIO()
    code = proxy.main(
        [],
        env={"SPECSTREAM_MCP_URL": "http://evil.example.com/mcp", "SPECSTREAM_API_KEY": "k"},
        stdin=io.StringIO(""),
        stdout=io.StringIO(),
        stderr=err,
    )
    assert code == 2
    assert "HTTPS" in err.getvalue()


def _keyless_names(argv: list[str], env: dict[str, str]) -> list[str]:
    out = io.StringIO()
    code = proxy.main(
        argv,
        env=env,
        stdin=io.StringIO('{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n'),
        stdout=out,
        stderr=io.StringIO(),
    )
    assert code == 0
    return [tool["name"] for tool in json.loads(out.getvalue())["result"]["tools"]]


def test_keyless_links_flag_lists_the_link_graph() -> None:
    assert _keyless_names(["--tools", "links"], {}) == list(proxy.PRESETS["links"])


def test_keyless_dora_env_lists_the_dora_tool() -> None:
    names = _keyless_names([], {"SPECSTREAM_MCP_TOOLS": "dora"})
    assert names == ["get_dora_subprocessors"]


def test_keyless_search_url_query_lists_the_search_tools() -> None:
    names = _keyless_names([], {"SPECSTREAM_MCP_URL": f"{BASE}?tools=search"})
    assert names == list(proxy.PRESETS["search"])


def test_keyless_comma_list_mixes_presets_and_names() -> None:
    names = _keyless_names(["--tools=dora,compile,check_domain_authority"], {})
    assert sorted(names) == ["check_domain_authority", "compile", "get_dora_subprocessors"]


def test_keyless_without_filter_lists_every_bundled_tool() -> None:
    names = _keyless_names([], {})
    assert len(names) == len(json.loads(proxy.TOOLS_FILE.read_text(encoding="utf-8")))
    assert {"get_backlinks", "get_site_intelligence", "get_anchor_texts"} <= set(names)


def test_every_preset_tool_is_bundled() -> None:
    bundled = {tool["name"] for tool in json.loads(proxy.TOOLS_FILE.read_text(encoding="utf-8"))}
    for preset, names in proxy.PRESETS.items():
        assert set(names) <= bundled, preset
