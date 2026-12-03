import assert from "node:assert/strict";
import test from "node:test";
import { Client } from "../dist/index.js";

type Call = { method: string; path: string; query: Record<string, string>; body: unknown };

function recorder(reply: (path: string) => { body: string; status?: number }) {
  const calls: Call[] = [];
  const client = new Client({
    apiKey: "fixture-key",
    fetch: async (url, init) => {
      const parsed = new URL(String(url));
      calls.push({
        method: init?.method || "GET",
        path: parsed.pathname,
        query: Object.fromEntries(parsed.searchParams),
        body: init?.body ?? null,
      });
      const { body, status } = reply(parsed.pathname);
      return new Response(body, { status: status ?? 200 });
    },
  });
  return { calls, client };
}

const envelope = (data: unknown) => ({ body: JSON.stringify({ data }) });

test("authority joins domains into one GET", async () => {
  const { calls, client } = recorder(() => envelope({ results: [{ domain: "stripe.com", authority: 91 }] }));
  const out = await client.authority(["stripe.com", "adyen.com"]);
  assert.deepEqual(out, { results: [{ domain: "stripe.com", authority: 91 }] });
  assert.deepEqual(calls[0], { method: "GET", path: "/v1/authority", query: { domains: "stripe.com,adyen.com" }, body: null });
  await client.authority("a.com, b.com");
  assert.equal(calls[1].query.domains, "a.com,b.com");
  assert.throws(() => client.authority([" "]));
});

test("backlinks, anchors and siteIntel use the live query names", async () => {
  const { calls, client } = recorder(() => envelope({ ok: true }));
  await client.backlinks("stripe.com", { limit: 20, direction: "outbound" });
  await client.anchors("stripe.com");
  await client.siteIntel("stripe.com");
  assert.deepEqual(calls.map((c) => [c.method, c.path, c.query]), [
    ["GET", "/v1/backlinks", { target: "stripe.com", limit: "20", direction: "outbound" }],
    ["GET", "/v1/anchors", { target: "stripe.com", limit: "50" }],
    ["GET", "/v1/site-intel", { domain: "stripe.com" }],
  ]);
});

test("doraSubprocessors returns the answer object, CSV text, or throws when not found", async () => {
  const answer = { ok: true, regulation: "DORA", subprocessors_count: 1, rows: [{ subprocessor_name: "AWS" }] };
  const { calls, client } = recorder((path) => (path ? { body: JSON.stringify(answer) } : { body: "" }));
  assert.deepEqual(await client.doraSubprocessors("stripe.com"), answer);
  assert.deepEqual(calls[0].query, { domain: "stripe.com", format: "json" });

  const csv = recorder(() => ({ body: "provider_domain,provider_legal_name\nstripe.com,Stripe\n" }));
  const text = await csv.client.doraSubprocessors("stripe.com", { format: "csv" });
  assert.ok(text.startsWith("provider_domain,"));
  assert.equal(csv.calls[0].query.format, "roi_csv");

  const missing = recorder(() => ({ body: JSON.stringify({ ok: false, error: { code: "domain_not_found" } }), status: 404 }));
  await assert.rejects(missing.client.doraSubprocessors("nothing.example"), (err: any) => err.status === 404);
});
