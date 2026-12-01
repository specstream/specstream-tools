import test from "node:test";
import assert from "node:assert/strict";
import {
  DEFAULT_MCP_URL,
  authorizationFromEnv,
  handleOfflineMessage,
  loadBundledTools,
  resolveMcpUrl,
} from "../bin/specstream-mcp.mjs";

test("resolveMcpUrl accepts default HTTPS and rejects non-HTTPS remote URLs", () => {
  assert.equal(resolveMcpUrl({}), DEFAULT_MCP_URL);
  assert.equal(resolveMcpUrl({ SPECSTREAM_MCP_URL: "http://127.0.0.1:8080/mcp" }), "http://127.0.0.1:8080/mcp");
  assert.throws(() => resolveMcpUrl({ SPECSTREAM_MCP_URL: "http://example.com/mcp" }));
});

test("authorizationFromEnv formats Bearer token cleanly", () => {
  assert.equal(authorizationFromEnv({ SPECSTREAM_API_KEY: "ss_test_123" }), "Bearer ss_test_123");
  assert.equal(authorizationFromEnv({ SPECSTREAM_API_KEY: "Bearer ss_test_123" }), "Bearer ss_test_123");
  assert.equal(authorizationFromEnv({}), "");
});

test("offline mode answers initialize, tools/list, and tools/call guidance", () => {
  const init = handleOfflineMessage({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-11-25" } });
  assert.equal(init.result.protocolVersion, "2025-11-25");
  assert.equal(init.result.serverInfo.name, "specstream");

  const tools = loadBundledTools();
  assert.ok(tools.length > 0, "expected bundled tools.json entries");
  const list = handleOfflineMessage({ jsonrpc: "2.0", id: 2, method: "tools/list" });
  assert.equal(list.result.tools.length, tools.length);

  const call = handleOfflineMessage({ jsonrpc: "2.0", id: 3, method: "tools/call", params: { name: "search_web" } });
  assert.equal(call.result.isError, true);
  assert.match(call.result.content[0].text, /SPECSTREAM_API_KEY/);
});
