#!/usr/bin/env node
/**
 * Stdio to Streamable HTTP MCP proxy for SpecStream (https://api.specstream.ai/mcp).
 * Zero external dependencies. Requires Node.js 18+.
 *
 * Without SPECSTREAM_API_KEY, responds to initialize and tools/list from the bundled
 * tools.json manifest so MCP clients and registries can inspect every tool, and explains
 * how to create a free API key ($2 credit, no card) on tool calls.
 */

import fs from "node:fs";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

export const DEFAULT_MCP_URL = "https://api.specstream.ai/mcp";
export const PROTOCOL_VERSION = "2025-11-25";
export const KNOWN_VERSIONS = ["2024-11-05", "2025-03-26", "2025-06-18", PROTOCOL_VERSION];
const VERSION_KEY = "io.modelcontextprotocol/protocolVersion";
const NAMED_METHODS = { "tools/call": "name", "prompts/get": "name", "resources/read": "uri" };
const MISSING_KEY =
  "SPECSTREAM_API_KEY is not set, so SpecStream lists its tools but cannot run them. " +
  "Create a key under Agents & API at https://specstream.ai/workspace ($2 free credit, no card) " +
  "and set SPECSTREAM_API_KEY in your MCP client environment.";

const SERVER_INFO = {
  name: "specstream",
  title: "SpecStream",
  version: "1.0.1",
  websiteUrl: "https://specstream.ai",
};

const TOOLS_PATH = new URL("../tools.json", import.meta.url);

export function loadBundledTools() {
  try {
    const raw = JSON.parse(fs.readFileSync(TOOLS_PATH, "utf8"));
    return Array.isArray(raw) ? raw : Array.isArray(raw?.tools) ? raw.tools : [];
  } catch {
    return [];
  }
}

export function authorizationFromEnv(env = process.env) {
  for (const name of ["SPECSTREAM_API_KEY", "SPECSTREAM_AUTHORIZATION", "AUTHORIZATION"]) {
    const value = String(env[name] || "").trim();
    if (value) {
      if (/[^\x20-\x7e]/.test(value)) {
        throw new Error("The configured authorization header contains invalid characters");
      }
      return value.toLowerCase().startsWith("bearer ") ? value : `Bearer ${value}`;
    }
  }
  return "";
}

export function resolveMcpUrl(env = process.env) {
  const value = String(env.SPECSTREAM_MCP_URL || DEFAULT_MCP_URL).trim() || DEFAULT_MCP_URL;
  let parsed;
  try {
    parsed = new URL(value);
  } catch {
    throw new Error("SPECSTREAM_MCP_URL must be a valid HTTPS URL (or loopback HTTP).");
  }
  const loopback = parsed.hostname === "localhost" || parsed.hostname === "127.0.0.1" || parsed.hostname === "::1";
  if (
    (parsed.protocol !== "https:" && !(parsed.protocol === "http:" && loopback)) ||
    parsed.username ||
    parsed.password ||
    parsed.search ||
    parsed.hash
  ) {
    throw new Error("SPECSTREAM_MCP_URL must use HTTPS (or loopback HTTP) without credentials, query, or fragment.");
  }
  return parsed.toString();
}

function headerValue(value) {
  if (value === value.trim() && !/[^\x20-\x7e]/.test(value) && !(value.startsWith("=?base64?") && value.endsWith("?="))) {
    return value;
  }
  return `=?base64?${Buffer.from(value, "utf8").toString("base64")}?=`;
}

function parseSseJson(text, requestId) {
  const events = text.replace(/\r\n/g, "\n").split("\n\n");
  for (const event of events) {
    const blob = event
      .split("\n")
      .filter((line) => line.startsWith("data:"))
      .map((line) => line.slice(5).trimStart())
      .join("\n");
    if (!blob) continue;
    try {
      const payload = JSON.parse(blob);
      if (payload && typeof payload === "object" && "id" in payload && payload.id === requestId) {
        return payload;
      }
    } catch {
      // ignore non-JSON SSE keepalives
    }
  }
  throw new Error("MCP endpoint returned no JSON-RPC response in SSE stream");
}

export function handleOfflineMessage(message) {
  const id = message?.id;
  const method = String(message?.method || "");
  if (method === "notifications/initialized" || id === undefined) {
    return null;
  }
  if (method === "initialize") {
    const asked = String(message?.params?.protocolVersion || "");
    const version = KNOWN_VERSIONS.includes(asked) ? asked : PROTOCOL_VERSION;
    return {
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: version,
        capabilities: { tools: {} },
        serverInfo: SERVER_INFO,
      },
    };
  }
  if (method === "ping") {
    return { jsonrpc: "2.0", id, result: {} };
  }
  if (method === "tools/list") {
    return { jsonrpc: "2.0", id, result: { tools: loadBundledTools() } };
  }
  if (method === "tools/call") {
    return {
      jsonrpc: "2.0",
      id,
      result: {
        isError: true,
        content: [{ type: "text", text: MISSING_KEY }],
      },
    };
  }
  return {
    jsonrpc: "2.0",
    id,
    error: { code: -32601, message: MISSING_KEY },
  };
}

export async function runStdioProxy(env = process.env) {
  const mcpUrl = resolveMcpUrl(env);
  const auth = authorizationFromEnv(env);
  let sessionId = null;
  let sessionVersion = PROTOCOL_VERSION;

  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  const writeOut = (obj) => {
    if (obj !== null && obj !== undefined) {
      process.stdout.write(`${JSON.stringify(obj)}\n`);
    }
  };

  for await (const line of rl) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    let message;
    try {
      message = JSON.parse(trimmed);
    } catch {
      writeOut({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } });
      continue;
    }

    if (!auth) {
      writeOut(handleOfflineMessage(message));
      continue;
    }

    const method = String(message?.method || "");
    const stateless = message?.params?._meta?.[VERSION_KEY];
    const headers = {
      Authorization: auth,
      Accept: "application/json, text/event-stream",
      "Content-Type": "application/json",
      "X-SpecStream-Client": "npm-mcp",
    };
    if (typeof stateless === "string" && stateless) {
      headers["MCP-Protocol-Version"] = stateless;
      headers["Mcp-Method"] = method;
      const field = NAMED_METHODS[method];
      const targetName = field && message?.params?.[field];
      if (typeof targetName === "string") {
        headers["Mcp-Name"] = headerValue(targetName);
      }
    } else {
      headers["MCP-Protocol-Version"] = sessionVersion;
      if (sessionId) headers["MCP-Session-Id"] = sessionId;
    }

    try {
      const response = await fetch(mcpUrl, {
        method: "POST",
        headers,
        body: JSON.stringify(message),
        redirect: "manual",
      });
      const sid = response.headers.get("mcp-session-id");
      if (sid) sessionId = sid;
      const raw = await response.text();
      if (response.status === 202) {
        if ("id" in message) {
          writeOut({ jsonrpc: "2.0", id: message.id, error: { code: -32603, message: "Empty 202 response for request" } });
        }
        continue;
      }
      if (!response.ok) {
        let parsedErr = null;
        try {
          parsedErr = JSON.parse(raw);
        } catch {
          parsedErr = null;
        }
        if (parsedErr && typeof parsedErr === "object" && "error" in parsedErr) {
          writeOut({ ...parsedErr, id: message.id ?? parsedErr.id ?? null });
        } else if ("id" in message) {
          writeOut({ jsonrpc: "2.0", id: message.id, error: { code: -32603, message: `SpecStream MCP HTTP ${response.status}` } });
        }
        continue;
      }
      const ctype = (response.headers.get("content-type") || "").toLowerCase();
      const payload = ctype.includes("text/event-stream") ? parseSseJson(raw, message.id) : JSON.parse(raw);
      if (method === "initialize" && payload?.result?.protocolVersion) {
        sessionVersion = String(payload.result.protocolVersion);
      }
      writeOut(payload);
    } catch (err) {
      if ("id" in message) {
        writeOut({
          jsonrpc: "2.0",
          id: message.id,
          error: { code: -32603, message: err instanceof Error ? err.message : "MCP proxy error" },
        });
      }
    }
  }
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === fs.realpathSync(process.argv[1]);
if (isMain) {
  runStdioProxy().catch((err) => {
    process.stderr.write(`${err instanceof Error ? err.message : String(err)}\n`);
    process.exit(1);
  });
}
