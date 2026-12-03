import * as vscode from "vscode";

// Every page the extension opens carries the same campaign tags, so sign-up counts the account under VS Code
// (finder/signup_sources.py reads utm_source and utm_medium from the sign-up address).
const TAGS = "utm_source=vscode&utm_medium=extension";

function base(): string {
  return (vscode.workspace.getConfiguration("specstream").get<string>("workspaceUrl") || "https://specstream.ai").replace(/\/+$/, "");
}

export function link(path: string): string {
  return `${base()}${path}${path.includes("?") ? "&" : "?"}${TAGS}`;
}

export const SIGN_UP = "/signup";
export const API_KEYS = "/workspace/keys";
export const BILLING = "/workspace/billing";

export function open(path: string): Thenable<boolean> {
  return vscode.env.openExternal(vscode.Uri.parse(link(path)));
}

/** Why a call stopped, when the person can fix it in one click. */
export type Fix = "credit" | "key" | "keyLimit";

export class NeedsFix extends Error {
  constructor(readonly fix: Fix, message: string) {
    super(message);
    this.name = "NeedsFix";
  }
}

const CREDIT_CODES = new Set(["insufficient_balance", "payment_required", "unfunded"]);

/** Reads an error from the API client or the MCP server and names the one-click fix, if there is one. */
export function fixFor(err: unknown): Fix | null {
  if (err instanceof NeedsFix) return err.fix;
  const e = err as { status?: unknown; code?: unknown; details?: { field?: unknown } } | null;
  const status = typeof e?.status === "number" ? e.status : null;
  const code = typeof e?.code === "string" ? e.code : null;
  if (status === 402 || (code && CREDIT_CODES.has(code))) return "credit";
  if (status === 401 || code === "invalid_token" || code === "insufficient_scope") return "key";
  // A spend over the key's own limit is a 403 that names the field to raise (finder/auth/access.py key_limit).
  if (status === 403 && e?.details?.field === "spend_cap_cents") return "keyLimit";
  return null;
}

export const FIX_TEXT: Record<Fix, { text: string; button: string; path: string }> = {
  credit: {
    text: "Your SpecStream balance is too low for this run. Add credit and ask again: top-ups never expire.",
    button: "Add credit",
    path: BILLING,
  },
  key: {
    text: "SpecStream did not accept your API key. Make a key that can search and spend, then run **SpecStream: Use an API Key Instead of Signing In**.",
    button: "Get an API key",
    path: API_KEYS,
  },
  keyLimit: {
    text: "Your API key reached its spending limit. Raise the limit on the key, or make a new one.",
    button: "Open API keys",
    path: API_KEYS,
  },
};
